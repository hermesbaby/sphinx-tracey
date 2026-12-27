import pytest
from sphinx.errors import ExtensionError

import sphinx_tracey


def test_installed_package():
    assert sphinx_tracey.__version__
    with pytest.raises(ExtensionError, match="no production extension"):
        sphinx_tracey.setup(None)
