"""Normalize inventory read inputs and explicit publication authority (REQ-068)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


class InventoryConfigurationError(ValueError):
    """Invalid inventory configuration; messages must not expose locators."""


# Built-in Git transports; external remote helpers are not configuration data.
_TRANSPORTS = {
    "http",
    "https",
    "ssh",
    "git",
    "file",
    "ftp",
    "ftps",
    "git+ssh",
    "ssh+git",
}
_SCP = re.compile(r"(?:[^@/\s:]+@)?(?:\[[^\]]+\]|[^/\s:]+):.+\Z")


def canonical_ref(value: str) -> str:
    """Return a full branch/tag ref or full commit hash, without guessing."""
    if re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", value):
        return value.lower()
    if value.startswith("refs/"):
        if not value.startswith(("refs/heads/", "refs/tags/")):
            raise InventoryConfigurationError("invalid inventory storage reference")
        name = value.split("/", 2)[2]
    else:
        name = value
        value = "refs/heads/" + value
    if (
        not name
        or name.startswith("-")
        or name.endswith(".")
        or ".." in name
        or "@{" in name
        or "@" in name
        or any(
            c.isspace() or ord(c) < 32 or ord(c) == 127 or c in "~^:?*[\\#%"
            for c in name
        )
        or any(
            not part or part.startswith(".") or part.endswith(".lock")
            for part in name.split("/")
        )
    ):
        raise InventoryConfigurationError("invalid inventory storage reference")
    return value


def split_locator(locator: str) -> tuple[str, str | None]:
    """Separate the VCS suffix from a URL path, never from its authority."""
    if "://" not in locator:
        return locator, None
    parts = urlsplit(locator)
    scheme = parts.scheme.removeprefix("git+")
    path, marker, suffix = parts.path.partition("@")
    if marker:
        if not path or path == "/" or parts.query or parts.fragment:
            raise InventoryConfigurationError("invalid inventory storage reference")
        ref = canonical_ref(suffix)
    else:
        ref = None
    return urlunsplit((scheme, parts.netloc, path, parts.query, parts.fragment)), ref


INDEX_NAME = "index.tracey.json"


def direct_index(locator: str) -> bool:
    """An explicit index locator, as distinct from a Git repository."""
    return urlsplit(locator).path.endswith("/" + INDEX_NAME) or (
        Path(locator).name == INDEX_NAME and "://" not in locator
    )


def _locator(value: object, confdir: Path) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InventoryConfigurationError("inventory locators must be nonblank strings")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise InventoryConfigurationError("invalid inventory locator")
    value = value.strip()
    if value.startswith("-"):
        raise InventoryConfigurationError("invalid inventory locator")
    if "://" in value:
        try:
            url, ref = split_locator(value)
            parts = urlsplit(url)
            if (
                parts.scheme in {"http", "https"}
                and not value.startswith("git+")
                and ref is None
                and parts.path.endswith("/")
                and not parts.path.rstrip("/").endswith(".git")
            ):
                url = urlunsplit(parts._replace(path=parts.path + INDEX_NAME))
                parts = urlsplit(url)
            if direct_index(url) and (
                parts.scheme not in {"http", "https"}
                or ref
                or parts.username
                or parts.password
                or parts.query
                or parts.fragment
            ):
                raise ValueError
            if parts.scheme not in _TRANSPORTS:
                raise ValueError
            if parts.scheme == "file":
                if not parts.path or parts.username or parts.password or parts.port:
                    raise ValueError
            elif (
                not parts.hostname
                or parts.port is not None
                and not 0 < parts.port <= 65535
            ):
                raise ValueError
            if parts.hostname and any(char.isspace() for char in parts.hostname):
                raise ValueError
        except ValueError:
            raise InventoryConfigurationError("invalid inventory URL") from None
        return url + ("@" + ref if ref else "")
    # Git's remote-helper form can execute an arbitrary helper. Do not pass it on.
    if re.match(r"^[^/\\:\s]+::", value) and not re.fullmatch(
        r"(?:[^@/\s:]+@)?\[[0-9a-fA-F:.%]+\]:.+", value
    ):
        raise InventoryConfigurationError("invalid inventory locator")
    # Git treats a colon before a slash as scp-style SSH, except drive paths on Windows.
    if (
        re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:/[^/]", value)
        and value.split(":", 1)[0].lower() in _TRANSPORTS
    ):
        raise InventoryConfigurationError("invalid inventory URL")
    path = Path(value)
    if not path.drive and not path.is_absolute() and _SCP.fullmatch(value):
        return value
    if not path.drive and not path.is_absolute() and ":" in value.split("/", 1)[0]:
        raise InventoryConfigurationError("invalid inventory locator")
    try:
        if value.endswith(("/", "\\")) and not path.name.endswith(".git"):
            path /= INDEX_NAME
        return str((confdir / path).resolve())
    except (OSError, RuntimeError):
        raise InventoryConfigurationError("invalid local inventory path") from None


def input_identity(locator: str) -> str:
    """Opaque identity without credentials or absolute paths in TIF."""
    locator, ref = split_locator(locator)
    if "://" in locator:
        parts = urlsplit(locator)
        host = parts.hostname or ""
        if ":" in host:
            host = f"[{host}]"
        if parts.port is not None:
            host += f":{parts.port}"
        locator = urlunsplit((parts.scheme, host, parts.path, "", ""))
    elif not Path(locator).is_absolute() and _SCP.fullmatch(locator):
        locator = re.sub(r"^[^@/\s:]+@", "", locator)
        locator = re.split(r"[?#]", locator, maxsplit=1)[0]
    if ref:
        locator += "\0" + ref
    return "inventory-" + hashlib.sha256(locator.encode()).hexdigest()


@dataclass(frozen=True)
class InventoryPlan:
    """A deterministic set of consumption locators and at most one write locator."""

    consume: tuple[str, ...]
    publish: str | None

    @classmethod
    def parse(cls, value: object, confdir: Path) -> InventoryPlan:
        """Validate the entire configuration before any repository is contacted."""
        readers: list = []
        publisher: str | None = None
        if isinstance(value, str):
            if value:
                publisher = _locator(value, confdir)
        elif isinstance(value, list):
            readers = value
        elif isinstance(value, dict):
            if value.keys() - {"consume", "publish"}:
                raise InventoryConfigurationError("unknown inventory configuration key")
            readers = value.get("consume", [])
            if not isinstance(readers, list):
                raise InventoryConfigurationError("inventory consume must be a list")
            if "publish" in value:
                publisher = _locator(value["publish"], confdir)
        else:
            raise InventoryConfigurationError(
                "inventory must be a string, list or mapping"
            )
        consumption = {_locator(reader, confdir) for reader in readers}
        if publisher is not None:
            if direct_index(publisher):
                raise InventoryConfigurationError("published indexes are read-only")
            _, ref = split_locator(publisher)
            if ref is not None and not ref.startswith("refs/heads/"):
                raise InventoryConfigurationError(
                    "inventory tag or commit is read-only"
                )
            consumption.add(publisher)
        if len({input_identity(locator) for locator in consumption}) != len(
            consumption
        ):
            raise InventoryConfigurationError(
                "conflicting locators for the same inventory identity"
            )
        return cls(tuple(sorted(consumption)), publisher)
