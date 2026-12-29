"""Read and write the sort names Steam keeps on disk.

Steam stores every custom sort name ("Properties > Sort as") in

    <Steam>/userdata/<account id>/config/cloudstorage/cloud-storage-namespace-3.json

as a JSON list of ``[app id, entry]`` pairs::

    ["345350", {"key": "345350", "timestamp": 1795236220,
                "value": "{\\"sa\\":\\"Final Fantasy 13-3\\"}", "version": "695"}]

A removed sort name stays in the file as ``{"key", "timestamp", "is_deleted": true}``.
``cloud-storage-namespace-3.modified.json`` lists the app ids whose entries
changed locally and still have to be uploaded. When Steam starts it uploads
those entries, raises the namespace version in ``cloud-storage-namespaces.json``,
stamps the entries with it and empties the ``.modified.json`` list.

So a change made with Steam closed is: rewrite the changed entries (without a
``version``), list their app ids in ``.modified.json`` and start Steam.
"""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import registry

NAMESPACE = "cloud-storage-namespace-3.json"
PENDING = "cloud-storage-namespace-3.modified.json"
VERSIONS = "cloud-storage-namespaces.json"
STEAMID64_BASE = 76561197960265728

_STORE_LINK = re.compile(r"store\.steampowered\.com/app/(\d+)")
_APP_TAG = re.compile(r"^(?:(.*?)\s*\()?app\s+(\d+)\)?$", re.IGNORECASE)


# --------------------------------------------------------------------------- where

def registry_steam_paths() -> list[Path]:
    """Steam folders recorded in the Windows registry (empty elsewhere).

    Steam writes its folder to ``HKCU\\Software\\Valve\\Steam`` (``SteamPath``)
    and the installer to ``HKLM\\SOFTWARE\\WOW6432Node\\Valve\\Steam``
    (``InstallPath``), which also covers Steam installed outside Program Files.
    """
    try:
        import winreg
    except ImportError:
        return []
    keys = [(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath")]
    out = []
    for hive, sub, name in keys:
        try:
            with winreg.OpenKey(hive, sub) as k:
                value, _ = winreg.QueryValueEx(k, name)
        except OSError:
            continue
        if isinstance(value, str) and value.strip():
            out.append(Path(value.strip()))
    return out


def steam_roots() -> list[Path]:
    """Usual Steam install folders for this system (existing or not).

    On Windows the folders in the registry come first.
    """
    home = Path.home()
    system = platform.system()
    if system == "Windows":
        roots = registry_steam_paths()
        roots += [Path(os.environ.get(v, "")) / "Steam" for v in ("ProgramFiles(x86)", "ProgramFiles")
                  if os.environ.get(v)]
        roots.append(Path("C:/Program Files (x86)/Steam"))
    elif system == "Darwin":
        roots = [home / "Library/Application Support/Steam"]
    else:
        roots = [home / ".steam/steam", home / ".local/share/Steam",
                 home / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
                 home / "snap/steam/common/.local/share/Steam"]
    seen, out = set(), []
    for r in roots:
        key = str(r).casefold()
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def find_cloudstorage(steam_dir: str | Path | None = None, account: str | None = None) -> Path:
    """The cloudstorage folder of one Steam account.

    Raises ``LookupError`` if none (or more than one, without ``account``) is found.
    """
    roots = [Path(steam_dir)] if steam_dir else steam_roots()
    found = []
    seen = set()
    for root in roots:
        users = root / "userdata"
        if not users.is_dir():
            continue
        for acc in sorted(users.iterdir()):
            cs = acc / "config" / "cloudstorage"
            real = str(cs.resolve()).casefold()
            if (cs / NAMESPACE).is_file() and real not in seen:
                seen.add(real)
                found.append(cs)
    if account:
        found = [cs for cs in found if cs.parent.parent.name == str(account)]
    if not found:
        where = ", ".join(str(r) for r in roots)
        raise LookupError(f"no Steam sort names found (looked in: {where}). "
                          "Use --steam-dir to point at your Steam folder, or --account.")
    if len(found) > 1:
        ids = ", ".join(cs.parent.parent.name for cs in found)
        raise LookupError(f"several Steam accounts found ({ids}); choose one with --account")
    return found[0]


def account_id(cloudstorage: Path) -> str:
    return cloudstorage.parent.parent.name


def steamid64(account: str | int) -> str:
    """SteamID64 of an account id (the userdata folder name)."""
    return str(STEAMID64_BASE + int(account))


def steam_running() -> bool | None:
    """True if a Steam client process is running, None if it cannot be told."""
    try:
        if platform.system() == "Windows":
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq steam.exe", "/NH", "/FO", "CSV"],
                                 capture_output=True, timeout=20).stdout
            return b'"steam.exe"' in out.lower()
        for name in ("steam", "steam_osx", "steamwebhelper"):
            r = subprocess.run(["pgrep", "-x", name], capture_output=True, timeout=20)
            if r.returncode == 0:
                return True
        return False
    except (OSError, subprocess.SubprocessError):
        return None


# --------------------------------------------------------------------------- file

@dataclass
class Store:
    """The sort-name file of one account, in its original order."""

    entries: list  # [[app id, entry dict], ...]

    @classmethod
    def load(cls, cloudstorage: Path) -> Store:
        data = json.loads((cloudstorage / NAMESPACE).read_text(encoding="utf-8"))
        return cls(data)

    def names(self) -> dict[str, str]:
        """Active sort names: app id -> sort name."""
        out = {}
        for key, e in self.entries:
            if e.get("is_deleted") or "value" not in e:
                continue
            try:
                sa = json.loads(e["value"]).get("sa")
            except (ValueError, AttributeError):
                continue
            if sa:
                out[key] = sa
        return out

    def deleted(self) -> int:
        return sum(1 for _, e in self.entries if e.get("is_deleted"))


def pending(cloudstorage: Path) -> list[str]:
    p = cloudstorage / PENDING
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else []


def namespace_version(cloudstorage: Path) -> str | None:
    p = cloudstorage / VERSIONS
    if not p.is_file():
        return None
    for ns, ver in json.loads(p.read_text(encoding="utf-8")):
        if ns == 3:
            return ver
    return None


def _dump(obj) -> str:
    # Same shape Steam writes: compact, UTF-8, no BOM.
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


# --------------------------------------------------------------------------- plan

@dataclass
class Plan:
    set: list = field(default_factory=list)      # (app id, old or None, new)
    clear: list = field(default_factory=list)    # (app id, old)
    same: int = 0

    @property
    def keys(self) -> list[str]:
        return [k for k, *_ in self.set] + [k for k, _ in self.clear]

    def __bool__(self) -> bool:
        return bool(self.set or self.clear)


def make_plan(store: Store, wanted: dict[str, str], clear_others: bool) -> Plan:
    """What to change so that the active names become ``wanted``.

    ``clear_others`` also removes every sort name that is not in ``wanted``
    (start from a clean library); otherwise those are left alone.
    """
    current = store.names()
    plan = Plan()
    if clear_others:
        for key, old in current.items():
            if key not in wanted:
                plan.clear.append((key, old))
    for key, new in wanted.items():
        old = current.get(key)
        if old == new:
            plan.same += 1
        else:
            plan.set.append((key, old, new))
    return plan


def apply_plan(store: Store, plan: Plan, now: int | None = None) -> Store:
    """New store with the plan applied (the input is not modified)."""
    now = int(time.time()) if now is None else now
    new = {k: {"key": k, "timestamp": now, "value": _dump({"sa": sa})} for k, _, sa in plan.set}
    new.update({k: {"key": k, "timestamp": now, "is_deleted": True} for k, _ in plan.clear})
    out = []
    for key, e in store.entries:
        out.append([key, new.pop(key)] if key in new else [key, e])
    out.extend([k, e] for k, e in new.items())
    return Store(out)


def backup(cloudstorage: Path, dest: str | Path | None = None) -> Path:
    """Copy the whole cloudstorage folder; returns the copy."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = Path(dest) if dest else Path.home() / "steam-sort-backups"
    target = base / f"cloudstorage-{account_id(cloudstorage)}-{stamp}"
    shutil.copytree(cloudstorage, target)
    return target


def _write_atomic(path: Path, text: str) -> None:
    """Replace ``path`` in one step: a crash leaves either the old file or the new one."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def write(cloudstorage: Path, store: Store, plan: Plan) -> None:
    """Write the new names and queue the changed app ids for upload.

    Each file is replaced atomically, so it is never left half written.
    """
    _write_atomic(cloudstorage / NAMESPACE, _dump(store.entries))
    queued = pending(cloudstorage)
    queued += [k for k in plan.keys if k not in queued]
    _write_atomic(cloudstorage / PENDING, _dump(queued))


# --------------------------------------------------------------------------- input

def store_ids(text: str) -> dict[str, list[str]]:
    """``Title: https://store.steampowered.com/app/123`` lines -> {match key: [app ids]}."""
    out: dict[str, list[str]] = {}
    for line in registry.split_lines(text):
        m = _STORE_LINK.search(line)
        if not m:
            continue
        title = registry.strip_bullet(line).split(": http", 1)[0].strip()
        ids = out.setdefault(registry.match_key(title), [])
        if m.group(1) not in ids:
            ids.append(m.group(1))
    return out


@dataclass
class Resolved:
    wanted: dict = field(default_factory=dict)   # app id -> sort name
    real: dict = field(default_factory=dict)     # app id -> real name
    errors: list = field(default_factory=list)
    skipped: list = field(default_factory=list)  # games not found: not owned yet
    cached: list = field(default_factory=list)   # (mapping, app id) found only in Steam's app cache


def resolve(mappings, library_text: str | None, current: dict[str, str] | None = None,
            cached: dict[str, list[str]] | None = None) -> Resolved:
    """Turn ``sort name -> real name`` lines into app ids.

    The app id comes from, in this order: the real name itself (``Title (app 123)``
    or ``app 123``), the library list (lines with store links), the game that
    already has exactly that sort name in Steam, or ``cached``: licensed apps
    from Steam's own cache (see ``appcache``), for games newer than the list.
    Games found nowhere are ``skipped`` (a registry also lists wishlist games
    you don't own yet).
    """
    ids = store_ids(library_text or "")
    by_sort: dict[str, list[str]] = {}
    for app, sa in (current or {}).items():
        by_sort.setdefault(sa, []).append(app)
    r = Resolved()
    for m in mappings:
        tag = _APP_TAG.match(m.real_name.strip())
        if tag:
            app, real = tag.group(2), (tag.group(1) or "").strip()
        else:
            found = ids.get(registry.match_key(m.real_name), [])
            if not found and len(by_sort.get(m.sort_name, [])) == 1:
                found = by_sort[m.sort_name]
            if not found and cached:
                found = cached.get(registry.match_key(m.real_name), [])
                if len(found) == 1:
                    r.cached.append((m, found[0]))
            if len(found) > 1:
                r.errors.append(f"line {m.line}: '{m.real_name}' matches several apps ({', '.join(found)}); "
                                f"write it as '{m.real_name} (app N)'")
                continue
            if not found:
                r.skipped.append(m)
                continue
            app, real = found[0], m.real_name
        if app in r.wanted and r.wanted[app] != m.sort_name:
            r.errors.append(f"line {m.line}: app {app} has two sort names: "
                            f"'{r.wanted[app]}' and '{m.sort_name}'")
            continue
        r.wanted[app] = m.sort_name
        r.real[app] = real or f"app {app}"
    return r


def running_note() -> str:
    return ("Steam is running. Quit it completely first (Steam > Exit, not just closing the window), "
            "otherwise it overwrites the file when it closes.")

