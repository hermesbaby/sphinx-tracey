"""Connect Tracey to the Sphinx build (design section 6.5)."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from myst_parser.parsers.sphinx_ import MystParser

from .collector import Collector, Destinations
from .diagnostics import Diagnostic
from .domain import ConfigurationError, TraceyDomain
from .export import ModelBuilder
from .federation import Federation
from .inventory_config import InventoryConfigurationError, InventoryPlan
from .links import ResolveReferences, remove_protection
from .localization import AfterLocale, BeforeLocale
from .parser import Parser
from .views import DIRECTIVES, tracey_view

if TYPE_CHECKING:
    from docutils import nodes
    from sphinx.application import Sphinx
    from sphinx.config import Config
    from sphinx.environment import BuildEnvironment


def register(app: Sphinx) -> None:
    if "myst_nb" in app.config.extensions:
        # MyST-NB registers MyST configuration/transforms itself and owns the
        # Markdown suffix. Loading myst_parser again duplicates registrations.
        app.setup_extension("myst_nb")
        from .notebooks import NotebookParser

        app.add_source_parser(NotebookParser, override=True)
    else:
        app.setup_extension("myst_parser")
    app.add_source_parser(Parser, override=True)
    app.add_config_value("tracey_source_language", "", "env", frozenset({str}))
    app.add_config_value("tracey_inventory", "", "", frozenset({Any}))
    # Register only to diagnose obsolete explicit configuration, including -D.
    app.add_config_value("tracey_inventory_url", None, "", frozenset({Any}))
    app.add_config_value("tracey_relationships", {}, "env", frozenset({dict}))
    app.add_config_value("tracey_vocabulary", {}, "env", frozenset({dict}))
    app.add_config_value("_tracey_vocabulary_fingerprint", "", "env", frozenset({str}))
    app.add_config_value("tracey_conjunctions", [], "env", frozenset({list, tuple}))
    app.add_config_value("tracey_constraints", [], "", frozenset({list, tuple}))
    app.add_config_value("tracey_id_format", "[{id}]", "env", frozenset({str}))
    app.add_config_value("tracey_tif_content", False, "", frozenset({bool}))
    app.add_config_value("tracey_tif_documents", "", "", frozenset({str}))
    app.add_domain(TraceyDomain)
    app.add_transform(Collector)
    app.add_transform(BeforeLocale)
    app.add_transform(AfterLocale)
    app.add_transform(Destinations)
    app.add_post_transform(ResolveReferences)
    app.add_node(tracey_view)
    for name, directive in DIRECTIVES.items():
        app.add_directive(name, directive)
    app.add_builder(ModelBuilder)
    app.add_css_file("tracey.css")
    app.connect("config-inited", check_configuration)
    app.connect("builder-inited", initialize)
    # After the collectors of Sphinx, which copy the titles.
    app.connect("doctree-read", clean_titles, priority=900)
    # After the handlers of other extensions that complete the environment.
    app.connect("env-updated", update, priority=900)
    app.connect("build-finished", publish)


def check_configuration(app: Sphinx, config: Config) -> None:
    """Use the defaults instead of invalid settings and report them."""
    from .registry import Constraint
    from .relationships import Vocabulary

    checks = {
        "tracey_relationships": lambda v: Vocabulary.create(v, include_builtin=False),
        "tracey_conjunctions": lambda v: Vocabulary.create(None, v),
        "tracey_constraints": lambda v: [Constraint.create(spec) for spec in v],
        "tracey_id_format": _check_format,
    }
    app._tracey_problems = problems = []
    app._tracey_inventory_plan = InventoryPlan((), None)
    try:
        if (
            "tracey_inventory_url" in config._raw_config
            or "tracey_inventory_url" in config.overrides
        ):
            raise InventoryConfigurationError(
                "tracey_inventory_url is obsolete; use tracey_inventory"
            )
        app._tracey_inventory_plan = InventoryPlan.parse(
            config.tracey_inventory, Path(app.confdir)
        )
        if app._tracey_inventory_plan.consume and config.project in (
            "",
            "Project name not set",
        ):
            raise InventoryConfigurationError(
                "the inventory needs the project name; set 'project' in conf.py"
            )
    except InventoryConfigurationError as exc:
        problems.append(Diagnostic("invalid_configuration", str(exc)))
        app._tracey_inventory_plan = InventoryPlan((), None)
    # Configuration may contain transport credentials. Keep them out of persisted
    # Sphinx configuration and use only the application-local normalized plan.
    config.tracey_inventory = ""
    config.tracey_inventory_url = None
    for name, check in checks.items():
        try:
            check(getattr(config, name))
        except (ConfigurationError, TypeError, AttributeError) as exc:
            problems.append(Diagnostic("invalid_configuration", f"{name}: {exc}"))
            config[name] = config.values[name].default
    # Resolve resource bytes before Sphinx compares the cached environment
    # configuration. A resource edit must invalidate collected typed claims.
    app._tracey_vocabulary_sources = {}
    try:
        vocabulary = Vocabulary.from_resources(
            config.tracey_vocabulary,
            Path(app.confdir),
            config.tracey_relationships,
            config.tracey_conjunctions,
            snapshots=app._tracey_vocabulary_sources,
        )
    except (ConfigurationError, TypeError, AttributeError) as exc:
        problems.append(
            Diagnostic("invalid_configuration", f"tracey_vocabulary: {exc}")
        )
        # Do not silently restore disabled defaults on resource failure.
        vocabulary = Vocabulary.create(
            conjunctions=config.tracey_conjunctions, include_builtin=False
        )
    app._tracey_vocabulary = vocabulary
    fingerprint = (
        sorted(vocabulary.phrases.items()),
        sorted(
            (key, sorted(map(repr, pairs))) for key, pairs in vocabulary.pairs.items()
        ),
        vocabulary.separator.pattern,
    )
    config["_tracey_vocabulary_fingerprint"] = hashlib.sha256(
        repr(fingerprint).encode("utf-8")
    ).hexdigest()
    static = str(Path(__file__).parent / "static")
    if static not in config.html_static_path:
        config.html_static_path.append(static)


def _check_format(value: str) -> None:
    try:
        text = value.format(id="ID")
    except (LookupError, ValueError) as exc:
        raise ConfigurationError(f"{value!r} is no valid format: {exc!r}") from exc
    if "ID" not in text:
        raise ConfigurationError(f"{value!r} must contain '{{id}}'")


def _domain(env: BuildEnvironment) -> TraceyDomain:
    return env.get_domain("tracey")


def initialize(app: Sphinx) -> None:
    """Synchronize the inventory before anything is read (REQ-032)."""
    app._tracey_started = datetime.now(UTC).isoformat()
    from .published_index import RENDERED

    if app.builder.name in RENDERED:
        Path(app.outdir, "index.tracey.json").unlink(missing_ok=True)
    domain = _domain(app.env)
    domain.app = app
    # Datatemplates falls back to a process-global template loader for builders
    # without one. Give each such builder its own native bridge instead.
    if (
        "sphinxcontrib.datatemplates" in app.extensions
        and getattr(app.builder, "templates", None) is None
    ):
        app.builder.create_template_bridge()
        app.builder.templates.init(app.builder)
    for suffix, name in app.config.source_suffix.items():
        parser = app.registry.source_parsers.get(name)
        if (
            parser is not None
            and issubclass(parser, MystParser)
            and not issubclass(parser, Parser)
        ):
            app._tracey_problems.append(
                Diagnostic(
                    "invalid_configuration",
                    f"{suffix} documents are read by {parser.__module__}.{parser.__name__}, which "
                    "does not know the syntax of sphinx-tracey",
                )
            )
    app._tracey_inventory = Federation.create(app)
    domain.external = app._tracey_inventory.load()


def clean_titles(app: Sphinx, doctree: nodes.document) -> None:
    """Keep the navigation free of internal marks (REQ-023)."""
    env = app.env
    for titles in (env.titles, env.longtitles, env.tocs):
        if env.docname in titles:
            remove_protection(titles[env.docname])


def update(app: Sphinx, env: BuildEnvironment) -> list[str]:
    """Derive the model when all documents are read and merged."""
    domain = _domain(env)
    domain.app = app
    return domain.update([*app._tracey_problems, *app._tracey_inventory.diagnostics])


def publish(app: Sphinx, exception: Exception | None) -> None:
    """Publish a snapshot of a valid, committed state (REQ-033)."""
    inventory = getattr(app, "_tracey_inventory", None)
    if exception is None and inventory is not None:
        from .published_index import write_rendered_index

        write_rendered_index(app)
        for diagnostic in inventory.publish(app):
            _domain(app.env).log(diagnostic)
