"""Read what the Steam client caches about apps and licences.

Steam keeps two binary files in ``<Steam>/appcache``:

* ``appinfo.vdf``: name, type, release date and content descriptors of every
  app the client has looked at (owned, family-shared, wishlisted, visited);
* ``packageinfo.vdf``: the packages (licences) the client knows about, with
  the app ids each one grants.

Both are read only. They let ``steam apply`` find a game that was bought after
the library list was made, and ``steam info`` show whether Steam marks a game
as *Adult Only Sexual Content*. Being in ``packageinfo.vdf`` is a good sign of
ownership, not proof: Steam keeps packages of expired free weekends and of
family members' games there too.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from pathlib import Path

APPINFO = "appinfo.vdf"
PACKAGEINFO = "packageinfo.vdf"

# Steam's content descriptor ids (store page "Mature Content Description").
DESCRIPTORS = {
    1: "Some Nudity or Sexual Content",
    2: "Frequent Violence or Gore",
    3: "Adult Only Sexual Content",
    4: "Frequent Nudity or Sexual Content",
    5: "General Mature Content",
}
ADULT_ONLY = 3

# App types that can be in the library with their own entry.
LIBRARY_TYPES = {"game", "application", "demo", "beta", "tool"}

_END = 8


@dataclass
class App:
    app: str
    name: str = ""
    type: str = ""
    released: int | None = None          # Unix time of the Steam release
    descriptors: tuple = field(default_factory=tuple)

    @property
    def adult(self) -> bool:
        return ADULT_ONLY in self.descriptors


def _cstring(b: bytes, i: int) -> tuple[str, int]:
    end = b.index(b"\0", i)
    return b[i:end].decode("utf-8", "replace"), end + 1


def _kv(b: bytes, i: int, strings: list[str] | None) -> tuple[dict, int]:
    """Binary KeyValues: type byte, key, value; 0x08 closes a section."""
    out: dict = {}
    while True:
        t = b[i]
        i += 1
        if t == _END:
            return out, i
        if strings is None:
            key, i = _cstring(b, i)
        else:
            key = strings[struct.unpack_from("<I", b, i)[0]]
            i += 4
        if t == 0:
            value, i = _kv(b, i, strings)
        elif t == 1:
            value, i = _cstring(b, i)
        elif t == 2:
            value = struct.unpack_from("<i", b, i)[0]
            i += 4
        elif t in (3, 4, 6):
            value = b[i:i + 4]
            i += 4
        elif t in (7, 10):
            value = struct.unpack_from("<Q", b, i)[0]
            i += 8
        else:
            raise ValueError(f"unknown value type {t} at byte {i - 1}")
        out[key] = value


def _numbers(section) -> tuple:
    if not isinstance(section, dict):
        return ()
    out = []
    for v in section.values():
        try:
            out.append(int(v))
        except (TypeError, ValueError):
            continue
    return tuple(out)


def parse_appinfo(data: bytes) -> dict[str, App]:
    """Apps in an ``appinfo.vdf`` (formats 27, 28 and 29)."""
    if len(data) < 8:
        raise ValueError("appinfo.vdf is too short")
    magic = struct.unpack_from("<I", data, 0)[0]
    version = magic & 0xFF
    if magic >> 8 != 0x075644 or version not in (0x27, 0x28, 0x29):
        raise ValueError(f"unknown appinfo.vdf format ({magic:#x})")
    i = 8
    strings = None
    end = len(data)
    if version >= 0x29:
        table = struct.unpack_from("<q", data, i)[0]
        i += 8
        count = struct.unpack_from("<I", data, table)[0]
        j, strings = table + 4, []
        for _ in range(count):
            s, j = _cstring(data, j)
            strings.append(s)
        end = table
    # per app: id, size, then (state, last update, token, sha1, change number[, binary sha1])
    header = 4 + 4 + 8 + 20 + 4 + (20 if version >= 0x28 else 0)
    apps: dict[str, App] = {}
    while i + 8 <= end:
        app_id, size = struct.unpack_from("<II", data, i)
        if app_id == 0:
            break
        start = i + 8
        i = start + size
        try:
            kv, _ = _kv(data, start + header, strings)
        except (ValueError, IndexError, struct.error):
            continue  # one damaged entry does not spoil the rest
        common = kv.get("appinfo", kv).get("common", {})
        if not isinstance(common, dict):
            continue
        released = common.get("steam_release_date") or common.get("original_release_date")
        try:
            released = int(released) if released else None
        except (TypeError, ValueError):
            released = None
        apps[str(app_id)] = App(
            app=str(app_id),
            name=str(common.get("name", "")),
            type=str(common.get("type", "")).lower(),
            released=released,
            descriptors=_numbers(common.get("content_descriptors")),
        )
    return apps


def parse_packageinfo(data: bytes) -> dict[str, set[str]]:
    """Packages in a ``packageinfo.vdf``: package id -> app ids."""
    if len(data) < 8:
        raise ValueError("packageinfo.vdf is too short")
    magic = struct.unpack_from("<I", data, 0)[0]
    version = magic & 0xFF
    if magic >> 8 != 0x065655 or version not in (0x27, 0x28):
        raise ValueError(f"unknown packageinfo.vdf format ({magic:#x})")
    i = 8
    out: dict[str, set[str]] = {}
    while i + 4 <= len(data):
        pkg = struct.unpack_from("<I", data, i)[0]
        i += 4
        if pkg == 0xFFFFFFFF:
            break
        i += 20 + 4 + (8 if version >= 0x28 else 0)   # sha1, change number[, token]
        kv, i = _kv(data, i, None)
        body = kv.get(str(pkg), kv)
        out[str(pkg)] = {str(a) for a in _numbers(body.get("appids"))}
    return out


@dataclass
class Cache:
    apps: dict[str, App] = field(default_factory=dict)
    packages: dict[str, set[str]] = field(default_factory=dict)

    def licensed(self) -> set[str]:
        """App ids granted by some known package (package 0 is Steam's free base pack)."""
        return {a for p, ids in self.packages.items() if p != "0" for a in ids}

    def find(self, text: str) -> list[App]:
        """Apps by id, or by exact name (ignoring ™ ® © and case)."""
        from .registry import match_key

        if text.strip().isdigit():
            app = self.apps.get(text.strip())
            return [app] if app else []
        key = match_key(text)
        return [a for a in self.apps.values() if a.name and match_key(a.name) == key]

    def owned_ids(self) -> dict[str, list[str]]:
        """Licensed library apps: match key -> app ids."""
        from .registry import match_key

        licensed = self.licensed()
        out: dict[str, list[str]] = {}
        for a in self.apps.values():
            if a.app in licensed and a.name and a.type in LIBRARY_TYPES:
                out.setdefault(match_key(a.name), []).append(a.app)
        return out


def steam_folder(cloudstorage: Path) -> Path:
    """``<Steam>`` from ``<Steam>/userdata/<account>/config/cloudstorage``."""
    return cloudstorage.parents[3]


def load(steam_dir: Path) -> Cache:
    """Read both files; a missing file gives an empty part."""
    cache = Cache()
    folder = Path(steam_dir) / "appcache"
    if (folder / APPINFO).is_file():
        cache.apps = parse_appinfo((folder / APPINFO).read_bytes())
    if (folder / PACKAGEINFO).is_file():
        cache.packages = parse_packageinfo((folder / PACKAGEINFO).read_bytes())
    return cache
