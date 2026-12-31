"""Provide the icons of one pinned Lucide distribution.

A build reads only the local, verified archive and never downloads it. Provide
it once with this command::

    python docs/_extensions/sphinx_icons/provider.py
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

PIN = Path(__file__).with_name("lucide.json")
#: The archive stays outside the extension source and is ignored by Git.
CACHE = Path(__file__).resolve().parents[3] / ".cache/sphinx-icons"
COMMAND = "python docs/_extensions/sphinx_icons/provider.py"


class ProviderError(Exception):
    """The pinned distribution is missing or does not match its digest."""


def pin() -> dict[str, str]:
    """Return the version, address, digest and license of the distribution."""
    data = json.loads(PIN.read_text(encoding="utf-8"))
    return data | {"file": data["url"].rsplit("/", 1)[1]}


def verified(content: bytes, origin: object) -> bytes:
    """Return *content* if it has the pinned digest."""
    algorithm, expected = pin()["integrity"].split("-", 1)
    digest = hashlib.new(algorithm, content).digest()
    if base64.b64encode(digest).decode() != expected:
        raise ProviderError(
            f"{origin} does not have the pinned digest; replace it with: {COMMAND}"
        )
    return content


class Provider:
    """The canonical icons of the verified local archive."""

    def __init__(self, cache: Path) -> None:
        archive = Path(cache) / pin()["file"]
        if not archive.is_file():
            raise ProviderError(
                f"the Lucide icons are missing ({archive}); provide them with: {COMMAND}"
            )
        verified(archive.read_bytes(), archive)
        self._graphics: dict[str, str] = {}
        with tarfile.open(archive) as upstream:
            for member in upstream:
                path = member.name.removeprefix("package/")
                if re.fullmatch(r"icons/[a-z0-9-]+\.svg", path):
                    self._graphics[path[6:-4]] = read(upstream, member)
                elif path == "icon-nodes.json":
                    canonical = json.loads(read(upstream, member))
                elif path == "LICENSE":
                    self.license = read(upstream, member)
        self.names = sorted(canonical)
        self._known = set(self.names)

    def __contains__(self, name: str) -> bool:
        return name in self._known

    def svg(self, name: str) -> str:
        """Return the unchanged upstream graphic."""
        return self._graphics[name]

    def canonical(self, alias: str) -> str | None:
        """Return the canonical name of an upstream *alias*."""
        if alias in self._known or alias not in self._graphics:
            return None

        def drawing(name: str) -> str:
            return self._graphics[name].split(">", 2)[2]

        wanted = drawing(alias)
        return next((n for n in self.names if drawing(n) == wanted), None)


def read(archive: tarfile.TarFile, member: tarfile.TarInfo) -> str:
    return archive.extractfile(member).read().decode("utf-8")


def download(url: str, attempts: int = 3) -> bytes:
    while True:
        attempts -= 1
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read()
        except OSError:
            if not attempts:
                raise
            time.sleep(5)


def provision(cache: Path = CACHE, url: str | None = None) -> Path:
    """Store the pinned distribution in *cache* after checking its digest."""
    target = Path(cache) / pin()["file"]
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        verified(target.read_bytes(), target)
        return target
    except (FileNotFoundError, ProviderError):
        pass
    url = url or pin()["url"]
    content = verified(download(url), url)
    # Another process may provide the same archive at the same time.
    temporary = target.with_name(f"{target.name}.{os.getpid()}")
    temporary.write_bytes(content)
    temporary.replace(target)
    return target


if __name__ == "__main__":
    try:
        print(provision())
    except (OSError, ProviderError) as exc:
        sys.exit(f"The Lucide icons are not available: {exc}")
