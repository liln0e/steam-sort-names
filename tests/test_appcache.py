import struct

import pytest

from steam_sort import appcache, steam
from steam_sort.cli import main
from test_steam import entry, make_steam


# ----------------------------------------------------------------- writers (tests only)

def _kv(d, keys=None):
    """Binary KeyValues; ``keys`` is the v29 string table (list, filled in place)."""
    out = b""
    for k, v in d.items():
        if keys is None:
            name = k.encode() + b"\0"
        else:
            if k not in keys:
                keys.append(k)
            name = struct.pack("<I", keys.index(k))
        if isinstance(v, dict):
            out += b"\x00" + name + _kv(v, keys)
        elif isinstance(v, int):
            out += b"\x02" + name + struct.pack("<i", v)
        else:
            out += b"\x01" + name + str(v).encode() + b"\0"
    return out + b"\x08"


def appinfo_bytes(apps, version=0x29):
    """apps: {app id: common dict}."""
    keys = [] if version >= 0x29 else None
    body = b""
    for app, common in apps.items():
        kv = _kv({"appinfo": {"appid": app, "common": common}}, keys)
        head = struct.pack("<IIQ", 2, 0, 0) + b"\0" * 20 + struct.pack("<I", 1)
        if version >= 0x28:
            head += b"\0" * 20
        data = head + kv
        body += struct.pack("<II", app, len(data)) + data
    body += struct.pack("<I", 0)
    magic = struct.pack("<II", 0x07564400 | version, 1)
    if version < 0x29:
        return magic + body
    table_at = 16 + len(body)
    table = struct.pack("<I", len(keys)) + b"".join(k.encode() + b"\0" for k in keys)
    return magic + struct.pack("<q", table_at) + body + table


def appinfo_shard_bytes(apps):
    """One format-42 shard (appinfo/appinfo_XX.vdf): header, 80-byte index, keys, data."""
    keys = []
    blobs = [b"\x11" * 20 + _kv({"appinfo": {"appid": app, "common": common}}, keys)
             for app, common in apps.items()]
    index, offset = b"", 0
    for app, blob in zip(apps, blobs, strict=True):
        index += struct.pack("<IIII", app, offset, len(blob), 0x40) + b"\0" * 64
        offset += len(blob)
    table = b"".join(k.encode() + b"\0" for k in keys)
    data = b"".join(blobs)
    head = struct.pack("<9I8x", 0x0756442A, 1, 0, 256, len(apps), len(index), len(keys), len(table), len(data))
    return head + index + table + data


def packageinfo_bytes(packages):
    """packages: {package id: [app ids]}."""
    out = struct.pack("<II", 0x06565528, 1)
    for pkg, apps in packages.items():
        kv = _kv({str(pkg): {"packageid": pkg, "appids": {str(i): a for i, a in enumerate(apps)}}})
        out += struct.pack("<I", pkg) + b"\0" * 20 + struct.pack("<I", 1) + struct.pack("<Q", 0) + kv
    return out + struct.pack("<I", 0xFFFFFFFF)


APPS = {
    70: {"name": "Half-Life", "type": "Game", "steam_release_date": 910396800},
    500: {"name": "New Game™", "type": "Game", "content_descriptors": {"0": 1, "1": 3}},
    501: {"name": "Wishlisted Game", "type": "Game"},
    502: {"name": "New Game Soundtrack", "type": "Music"},
}
PACKAGES = {0: [501], 10: [70], 20: [500, 502]}


def add_cache(cs, version=0x29):
    folder = appcache.steam_folder(cs) / "appcache"
    folder.mkdir()
    if version == 0x2A:
        (folder / appcache.APPINFO_SHARDS).mkdir()
        (folder / appcache.APPINFO_SHARDS / "appinfo_00.vdf").write_bytes(appinfo_shard_bytes(APPS))
    else:
        (folder / appcache.APPINFO).write_bytes(appinfo_bytes(APPS, version))
    (folder / appcache.PACKAGEINFO).write_bytes(packageinfo_bytes(PACKAGES))


# ----------------------------------------------------------------- parsing

@pytest.mark.parametrize("version", [0x27, 0x28, 0x29])
def test_parse_appinfo_versions(version):
    apps = appcache.parse_appinfo(appinfo_bytes(APPS, version))
    assert apps["70"].name == "Half-Life" and apps["70"].type == "game"
    assert apps["70"].released == 910396800
    assert apps["500"].adult and apps["500"].descriptors == (1, 3)
    assert not apps["70"].adult


def test_parse_appinfo_shard():
    apps = appcache.parse_appinfo_shard(appinfo_shard_bytes(APPS))
    assert apps["70"].name == "Half-Life" and apps["70"].released == 910396800
    assert apps["500"].adult and apps["502"].type == "music"
    assert appcache.parse_appinfo(appinfo_shard_bytes(APPS)).keys() == apps.keys()
    assert appcache.parse_appinfo_shard(appinfo_shard_bytes({})) == {}


def test_load_reads_shards_and_skips_damaged_ones(tmp_path):
    folder = tmp_path / "appcache"
    (folder / appcache.APPINFO_SHARDS).mkdir(parents=True)
    (folder / appcache.APPINFO).write_bytes(appinfo_bytes({70: {"name": "Old Name", "type": "Game"}}))
    shards = folder / appcache.APPINFO_SHARDS
    (shards / "appinfo_00.vdf").write_bytes(appinfo_shard_bytes({70: APPS[70], 501: APPS[501]}))
    (shards / "appinfo_01.vdf").write_bytes(appinfo_shard_bytes({500: APPS[500]}))
    (shards / "appinfo_02.vdf").write_bytes(b"garbage!" * 10)
    (folder / appcache.PACKAGEINFO).write_bytes(packageinfo_bytes(PACKAGES))
    cache = appcache.load(tmp_path)
    assert cache.apps["70"].name == "Half-Life"          # the shard wins over a stale appinfo.vdf
    assert set(cache.apps) == {"70", "500", "501"}
    assert cache.owned_ids()["new game"] == ["500"]


def test_parse_rejects_other_files():
    with pytest.raises(ValueError):
        appcache.parse_appinfo(b"not a steam file")
    with pytest.raises(ValueError):
        appcache.parse_packageinfo(b"\0" * 4)
    with pytest.raises(ValueError):
        appcache.parse_appinfo_shard(b"\0" * 64)


def test_licensed_skips_base_package_and_non_library_types():
    c = appcache.Cache(appcache.parse_appinfo(appinfo_bytes(APPS)),
                       appcache.parse_packageinfo(packageinfo_bytes(PACKAGES)))
    assert c.licensed() == {"70", "500", "502"}
    owned = c.owned_ids()
    assert owned["new game"] == ["500"]           # ™ ignored, soundtrack left out
    assert "wishlisted game" not in owned          # only in package 0
    assert [a.app for a in c.find("NEW GAME")] == ["500"]
    assert [a.app for a in c.find("70")] == ["70"]


# ----------------------------------------------------------------- CLI

@pytest.fixture(params=[0x29, 0x2A], ids=["appinfo.vdf", "shards"])
def steam_dir(tmp_path, monkeypatch, request):
    cs = make_steam(tmp_path, [entry("70", "Half Life 01")])
    add_cache(cs, request.param)
    monkeypatch.setattr(steam, "steam_running", lambda: False)
    return cs, tmp_path


def test_apply_finds_new_game_in_cache(steam_dir, capsys):
    cs, tmp = steam_dir
    names = tmp / "names.txt"
    names.write_text("Zx Adult. New Game -> New Game\nWish 01 -> Wishlisted Game\n", encoding="utf-8")
    assert main(["steam", "apply", str(names), "--steam-dir", str(tmp / "Steam")]) == 0
    out = capsys.readouterr().out
    assert "only in Steam's own cache" in out and "New Game (app 500)" in out
    assert "(none)  =>  Zx Adult. New Game" in out
    assert "line 2: Wishlisted Game" in out        # not licensed: skipped, not set


def test_apply_works_without_cache(tmp_path, monkeypatch, capsys):
    make_steam(tmp_path, [entry("70", "Half Life 01")])
    monkeypatch.setattr(steam, "steam_running", lambda: False)
    names = tmp_path / "names.txt"
    names.write_text("Half Life 01 -> Half-Life (app 70)\n", encoding="utf-8")
    assert main(["steam", "verify", str(names), "--steam-dir", str(tmp_path / "Steam")]) == 0
    assert "OK: 1 sort names" in capsys.readouterr().out


def test_info_shows_adult_flag_and_sort_name(steam_dir, capsys):
    _, tmp = steam_dir
    assert main(["steam", "info", "New Game", "--steam-dir", str(tmp / "Steam")]) == 0
    out = capsys.readouterr().out
    assert "Adult Only Sexual Content" in out and "adult     yes" in out
    assert main(["steam", "info", "70", "--steam-dir", str(tmp / "Steam")]) == 0
    out = capsys.readouterr().out
    assert "released  1998-11-07" in out and "sort name Half Life 01" in out
    assert main(["steam", "info", "Unknown", "--steam-dir", str(tmp / "Steam")]) == 1


def test_damaged_cache_is_a_note_not_a_crash(steam_dir, capsys):
    cs, tmp = steam_dir
    (appcache.steam_folder(cs) / "appcache" / appcache.APPINFO).write_bytes(b"garbage!")
    names = tmp / "names.txt"
    names.write_text("Half Life 01 -> Half-Life (app 70)\n", encoding="utf-8")
    assert main(["steam", "verify", str(names), "--steam-dir", str(tmp / "Steam")]) == 0
    assert "could not read Steam's app cache" in capsys.readouterr().out
