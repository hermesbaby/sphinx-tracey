"""Tracey package bootstrap; semantic processing is not implemented yet."""

from importlib.metadata import version

__version__ = version("sphinx-tracey")


def setup(app):
    """Fail explicitly rather than silently produce an untraced build."""
    from sphinx.errors import ExtensionError

    raise ExtensionError(
        "sphinx-tracey is under development; no production extension yet"
    )
