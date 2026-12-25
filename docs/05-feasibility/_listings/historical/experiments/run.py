import platform
import sys
import tempfile
from pathlib import Path

import builds
import live
import positions
import scopes

print(platform.platform(), sys.version)
positions.check()
scopes.check()
scopes.check_parsed()
root = Path(tempfile.mkdtemp(prefix="tracey-"))
print("Artifacts", root)
builds.run(root)
live.run(root)
