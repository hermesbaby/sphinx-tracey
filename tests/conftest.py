"""Preserve executable trace associations in the ordinary JUnit evidence."""

import json
import os
import re
from pathlib import Path

import pytest


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    manifest = os.environ.get("TRACEY_TEST_COLLECTION")
    # Every parallel worker collects the same tests; only one writes the file.
    if manifest and os.environ.get("PYTEST_XDIST_WORKER", "gw0") == "gw0":
        Path(manifest).write_text(
            json.dumps([item.nodeid for item in items], indent=2) + "\n",
            encoding="utf-8",
        )
    for item in items:
        item.user_properties.append(("tracey.nodeid", item.nodeid))
        function = getattr(item, "obj", None)
        module = getattr(item, "module", None)
        # Keep function-level associations distinct from contextual module-level
        # statements. Neither by itself proves every scenario subfixture passed.
        for key, source in (
            ("tracey.function", function),
            ("tracey.module", module),
        ):
            doc = getattr(source, "__doc__", "") or ""
            ids = sorted(set(re.findall(r"\b(?:TST|REQ)-\d+\b", doc)))
            if ids:
                item.user_properties.append((key, ",".join(ids)))
