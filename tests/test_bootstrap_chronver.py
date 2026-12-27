import runpy
from datetime import date
from pathlib import Path

import pytest

tool = runpy.run_path(str(Path(__file__).parents[1] / "tools/chronver.py"))
validate = tool["validate"]
today = date(2026, 12, 27)


def test_valid():
    validate(["v2026.12.26.1", "v2026.12.27.2"], "v2026.12.27.2", today)


@pytest.mark.parametrize(
    "tags",
    [
        ["v2026.02.30.1"],
        ["v2026.12.27.01"],
        ["v2026.12.27.2"],
        ["v2026.12.28.1"],
        ["v2026.12.26.2", "v2026.12.27.1"],
    ],
)
def test_invalid(tags):
    with pytest.raises(ValueError):
        validate(tags, tags[-1], today)
