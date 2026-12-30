"""Retain former HTML routes after relocating active binder documents."""

import html
import json
import posixpath
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROUTES = Path(__file__).with_name("routes.json")


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.ids.update(value for key, value in attrs if key == "id" and value)


def ids(path):
    parser = Anchors()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.ids


def route_plan(root, legacy, entry):
    candidates = defaultdict(list)
    for page in entry["pages"]:
        for anchor in ids(root / page):
            candidates[anchor].append(page)

    def relative(page):
        return posixpath.relpath(page, posixpath.dirname(legacy) or ".")

    fragments = {}
    for anchor, pages in sorted(candidates.items()):
        preferred = entry["preferred"].get(anchor)
        if preferred in pages:
            page = preferred
        elif len(pages) == 1:
            page = pages[0]
        else:
            continue
        fragments[anchor] = relative(page) + "#" + quote(anchor, safe="")
    return {
        "default": relative(entry["default"]),
        "pages": [relative(page) for page in entry["pages"]],
        "fragments": fragments,
    }


def render(plan):
    data = json.dumps(plan, ensure_ascii=True).replace("<", "\\u003c")
    links = "\n".join(
        f'<li><a href="{html.escape(page, quote=True)}">{html.escape(page)}</a></li>'
        for page in plan["pages"]
    )
    default = html.escape(plan["default"], quote=True)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="tracey-legacy-route" content="1">
<title>Documentation moved</title>
</head>
<body>
<h1>Documentation moved</h1>
<p>The documentation is now organized into reader-oriented parts.</p>
<p><a href="{default}">Continue to the new location</a>.</p>
<ul>{links}</ul>
<script type="application/json" id="legacy-route">{data}</script>
<script>
const route = JSON.parse(document.getElementById("legacy-route").textContent);
let fragment = location.hash.slice(1);
try {{ fragment = decodeURIComponent(fragment); }} catch (_) {{ /* retain raw value */ }}
const known = Object.hasOwn(route.fragments, fragment);
location.replace(known ? route.fragments[fragment] : route.default + location.hash);
</script>
</body>
</html>
"""


def write_legacy_routes(app, exception):
    if exception is not None or app.builder.name != "html":
        return
    root = Path(app.outdir)
    for legacy, entry in json.loads(ROUTES.read_text(encoding="utf-8")).items():
        target = root / legacy
        plan = route_plan(root, legacy, entry)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(plan), encoding="utf-8")
