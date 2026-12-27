"""Engineering traceability in plain Markdown for Sphinx.

Enable it with ``extensions = ["sphinx_tracey"]``. See ``docs/`` for the
requirements (REQ-...), the design (DD-..., ADR-..., RSK-...) and the test
specification (TST-...).
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sphinx.application import Sphinx

try:
    # DD-15: the runtime version comes from the distribution metadata only.
    __version__ = version("sphinx-tracey")
except PackageNotFoundError:  # running from a source tree that is not installed
    __version__ = "0.0.0"

#: Increment when the attributes stored in document trees change (REQ-037).
ENV_VERSION = 2


def setup(app: Sphinx) -> dict[str, Any]:
    """Register the extension."""
    # Imported here to keep the pure modules usable without Sphinx.
    from .extension import register

    register(app)
    return {
        "version": __version__,
        "env_version": ENV_VERSION,
        # REQ-037, DD-13: verified by TST-28.
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
