"""Render named Lucide icons as decorative graphics in HTML and PDF.

See docs/index.md in this directory for the component specification.
"""

from __future__ import annotations

import hashlib
import posixpath
import re
import subprocess
from difflib import get_close_matches
from functools import lru_cache
from pathlib import Path

from docutils import nodes
from sphinx.errors import ExtensionError
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective, SphinxRole

from .provider import CACHE, Provider, ProviderError, pin

logger = logging.getLogger(__name__)

NUMBER = r"\d+(?:\.\d+)?"
#: The pattern of each option and the limits of its numeric value.
OPTIONS = {
    "size": (re.compile(rf"({NUMBER})em"), 0.5, 8),
    "stroke-width": (re.compile(rf"({NUMBER})"), 0.5, 4),
    "color": (re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})"), None, None),
}
STYLES = {
    "success": {"color": "#2e7d32"},
    "warning": {"color": "#b45309"},
    "danger": {"color": "#c62828"},
    "info": {"color": "#1565c0"},
    "muted": {"color": "#616161"},
}
#: The distance between the baseline and the lower edge, relative to the size.
DEPTH = 0.125


class IconError(ValueError):
    """An invalid icon role, with the subtype of its warning."""

    def __init__(self, subtype: str, message: str) -> None:
        super().__init__(message)
        self.subtype = subtype


class icon(nodes.Inline, nodes.Element):
    """A decorative icon, which has no text. Builders without graphics omit it."""


class icon_image(nodes.image):
    """An icon with its generated graphic for the current builder."""


@lru_cache(maxsize=1)
def load_icons(cache: str) -> Provider:
    """Read the archive once for each process, and only if icons are used."""
    return Provider(Path(cache))


def check_option(key: str, value: str) -> None:
    if key not in OPTIONS:
        raise IconError("invalid_option", f"unknown option {key!r}")
    pattern, low, high = OPTIONS[key]
    match = pattern.fullmatch(value)
    if not match or (low is not None and not low <= float(match[1]) <= high):
        raise IconError(
            "invalid_option", f"invalid value {value!r} for the option {key!r}"
        )


def parse(text: str, styles: dict[str, dict[str, str]]) -> tuple[str, dict[str, str]]:
    """Return the name and the validated options of a role."""
    name, *fields = (field.strip() for field in text.split(";"))
    explicit: dict[str, str] = {}
    for field in fields:
        key, separator, value = (part.strip() for part in field.partition("="))
        if not separator:
            raise IconError(
                "invalid_option", f"expected key=value instead of {field!r}"
            )
        if key in explicit:
            raise IconError("invalid_option", f"repeated option {key!r}")
        if key == "style":
            if value not in styles:
                raise IconError("invalid_option", f"unknown style {value!r}")
        else:
            check_option(key, value)
        explicit[key] = value
    style = explicit.pop("style", None)
    return name, (styles[style] if style else {}) | explicit


def check_name(name: str, icons: Provider) -> None:
    if name in icons:
        return
    message = f"unknown icon {name!r}"
    if canonical := icons.canonical(name):
        message += f"; use the canonical name {canonical!r}"
    elif matches := get_close_matches(name, icons.names, n=1):
        message += f"; did you mean {matches[0]!r}?"
    raise IconError("unknown_icon", message)


class IconRole(SphinxRole):
    def run(self):
        try:
            name, options = parse(self.text, self.config.icons_styles)
            check_name(name, load_icons(str(self.config.icons_cache)))
        except IconError as exc:
            logger.warning(
                "%s",
                exc,
                location=self.get_location(),
                type="icons",
                subtype=exc.subtype,
            )
        except ProviderError as exc:
            warn_provider(exc)
        else:
            return [icon(name=name, options=options)], []
        # Do not keep the result of a problem for the next build.
        self.env.note_reread()
        return [nodes.problematic(self.rawtext, self.rawtext)], []


class IconCatalog(SphinxDirective):
    """List every canonical icon of the pinned distribution."""

    def run(self):
        try:
            names = load_icons(str(self.config.icons_cache)).names
        except ProviderError as exc:
            warn_provider(exc)
            self.env.note_reread()
            return []
        items = nodes.bullet_list(bullet="-", classes=["icon-catalog"])
        for name in names:
            text = nodes.paragraph()
            text += [icon(name=name, options={}), nodes.Text(" ")]
            text += nodes.literal(name, name)
            items += nodes.list_item("", text)
        return [items]


def warn_provider(exc: ProviderError) -> None:
    logger.warning("%s", str(exc), type="icons", subtype="provider", once=True)


def separate_titles(app, doctree) -> None:
    """Move the space beside an icon from the title text to the icon.

    Bookmarks, tables of contents, page titles and the search index then
    contain exactly the visible words.
    """
    for title in doctree.findall(nodes.title):
        for node in list(title.findall(icon)):
            index = node.parent.index(node)
            following = node.parent[index + 1 : index + 2]
            previous = node.parent[index - 1 : index] if index else []
            if following and isinstance(following[0], nodes.Text) and not previous:
                text = following[0].astext()
                node["after"] = text != text.lstrip()
                node.parent[index + 1] = nodes.Text(text.lstrip())
            elif previous and isinstance(previous[0], nodes.Text) and not following:
                text = previous[0].astext()
                node["before"] = text != text.rstrip()
                node.parent[index - 1] = nodes.Text(text.rstrip())


def omit_from_contents(app, doctree) -> None:
    """Keep the entries of the navigation free of decorative graphics."""
    env, docname = app.env, app.env.docname
    for tree in (env.tocs[docname], env.titles[docname], env.longtitles[docname]):
        for node in list(tree.findall(icon)):
            node.parent.remove(node)


class RenderIcons(SphinxPostTransform):
    """Generate the graphics of the used icons for the current builder."""

    default_priority = 100
    formats = ("html", "latex")

    def run(self, **kwargs) -> None:
        used = list(self.document.findall(icon))
        if not used:
            return
        try:
            icons = load_icons(str(self.config.icons_cache))
        except ProviderError as exc:
            raise ExtensionError(str(exc)) from exc
        folder = Path(self.app.doctreedir) / "icons"
        folder.mkdir(parents=True, exist_ok=True)
        graphics = [self.graphic(folder, icons, node) for node in used]
        if self.app.builder.format == "latex":
            convert(sorted(set(graphics)))
        self.publish(store(folder / "lucide-license.txt", icons.license))
        for node, path in zip(used, graphics, strict=True):
            candidates = {"image/svg+xml": str(path)}
            if self.app.builder.format == "latex":
                self.publish(path)
                path = path.with_suffix(".pdf")
                candidates = {"application/pdf": str(path)}
            self.env.images.add_file(self.env.docname, str(path))
            node.replace_self(
                icon_image(
                    uri=str(path),
                    candidates=candidates,
                    alt="",
                    size=node["options"].get("size", "1em"),
                    before=node.get("before", False),
                    after=node.get("after", False),
                )
            )

    def graphic(self, folder: Path, icons: Provider, node: icon) -> Path:
        """Return the SVG file for the name and options of *node*.

        The digest covers the upstream revision, the drawing and the options.
        An SVG image cannot inherit the text color, so the color is explicit.
        """
        options = node["options"]
        svg = icons.svg(node["name"])
        svg = svg.replace("currentColor", options.get("color", "#000000"))
        width = options.get("stroke-width", "2")
        svg = svg.replace('stroke-width="2"', f'stroke-width="{width}"')
        digest = hashlib.sha256(svg.encode()).hexdigest()[:8]
        return store(folder / f"{node['name']}-{digest}.svg", svg)

    def publish(self, path: Path) -> None:
        """Let the builder copy *path* together with its images."""
        name = self.env.images.add_file(self.env.docname, str(path))
        self.app.builder.images[str(path)] = name


def store(path: Path, text: str) -> Path:
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")
    return path


def convert(graphics: list[Path]) -> None:
    """Convert new graphics to vector PDF files beside them, in one process."""
    new = [path for path in graphics if not path.with_suffix(".pdf").is_file()]
    if not new:
        return
    try:
        subprocess.run(
            ["inkscape", "--export-type=pdf", *map(str, new)],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ExtensionError(f"The conversion of icons failed: {exc}") from exc
    if missing := [p.name for p in new if not p.with_suffix(".pdf").is_file()]:
        raise ExtensionError(f"The conversion of icons failed: {', '.join(missing)}")


def html_icon(translator, node: icon_image) -> None:
    builder = translator.builder
    source = posixpath.join(builder.imgpath, builder.images[node["uri"]])
    size = node["size"]
    depth = f"{float(size.removesuffix('em')) * DEPTH:g}em"
    translator.body.append(
        " "
        * node["before"]
        + f'<img class="icon" src="{translator.attval(source)}" alt=""'
        f' style="width: {size}; height: {size}; vertical-align: -{depth}" />'
        + " "
        * node["after"]
    )
    raise nodes.SkipNode


def latex_icon(translator, node: icon_image) -> None:
    size = node["size"]
    depth = f"{float(size.removesuffix('em')) * DEPTH:g}em"
    graphic = translator.builder.images[node["uri"]]
    code = rf"\raisebox{{-{depth}}}{{\includegraphics[height={size}]{{{graphic}}}}}"
    space = "~" * node["before"], "~" * node["after"]
    # PDF bookmarks contain only the words of a heading.
    translator.body.append(rf"\texorpdfstring{{{space[0]}{code}{space[1]}}}{{}}")
    raise nodes.SkipNode


def skip(translator, node) -> None:
    raise nodes.SkipNode


def check_styles(app, config) -> None:
    config.icons_styles = STYLES | config.icons_styles
    for name, options in config.icons_styles.items():
        for key, value in options.items():
            try:
                check_option(key, value)
            except IconError as exc:
                raise ExtensionError(f"icons_styles: {name}: {exc}") from exc


def setup(app):
    app.add_config_value("icons_cache", str(CACHE), "", (str, Path))
    app.add_config_value("icons_styles", {}, "env", (dict,))
    # Another pinned distribution invalidates the documents.
    app.add_config_value("icons_integrity", lambda config: pin()["integrity"], "env")
    omitted = dict.fromkeys(("text", "man", "texinfo"), (skip, None))
    app.add_node(icon, html=(skip, None), latex=(skip, None), **omitted)
    app.add_node(icon_image, html=(html_icon, None), latex=(latex_icon, None))
    app.add_role("icon", IconRole())
    app.add_directive("icon-catalog", IconCatalog)
    app.add_post_transform(RenderIcons)
    app.connect("config-inited", check_styles)
    app.connect("doctree-read", separate_titles, priority=100)
    app.connect("doctree-read", omit_from_contents, priority=900)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
