import json
from pathlib import Path

import pytest

from steam_sort import registry, steam, wishlist
from steam_sort.cli import main

LIBRARY = """# library
- Half-Life: https://store.steampowered.com/app/70
- Half-Life 2: https://store.steampowered.com/app/220
- The Forest: https://store.steampowered.com/app/242760
- Portal 2: https://store.steampowered.com/app/620
"""


def make_steam(tmp_path, entries, pending=(), account="123"):
    cs = tmp_path / "Steam" / "userdata" / account / "config" / "cloudstorage"
    cs.mkdir(parents=True)
    (cs / steam.NAMESPACE).write_text(json.dumps(entries, separators=(",", ":")), encoding="utf-8")
    (cs / steam.PENDING).write_text(json.dumps(list(pending)), encoding="utf-8")
    (cs / steam.VERSIONS).write_text('[[3,"10"],[1,"5"]]', encoding="utf-8")
    return cs


def entry(app, sa=None, version="10"):
    e = {"key": app, "timestamp": 1}
    if sa is None:
        e["is_deleted"] = True
    else:
        e["value"] = json.dumps({"sa": sa}, separators=(",", ":"))
    e["version"] = version
    return [app, e]


@pytest.fixture
def fake(tmp_path, monkeypatch):
    cs = make_steam(tmp_path, [entry("70", "Half Life 01"), entry("620", "Old Name"), entry("999", None)])
    monkeypatch.setattr(steam, "steam_running", lambda: False)
    lib = tmp_path / "library.md"
    lib.write_text(LIBRARY, encoding="utf-8")
    want = tmp_path / "names.txt"
    want.write_text("Half Life 01 -> Half-Life\nHalf Life 02 -> Half-Life 2\n", encoding="utf-8")
    common = ["--steam-dir", str(tmp_path / "Steam"), "--library", str(lib),
              "--backup-dir", str(tmp_path / "backups")]
    return cs, want, common, tmp_path


def test_store_reads_active_names(fake):
    cs, *_ = fake
    store = steam.Store.load(cs)
    assert store.names() == {"70": "Half Life 01", "620": "Old Name"}
    assert store.deleted() == 1
    assert steam.namespace_version(cs) == "10"


def test_find_cloudstorage_and_steamid(fake, tmp_path):
    cs, *_ = fake
    assert steam.find_cloudstorage(tmp_path / "Steam") == cs
    assert steam.steamid64("1") == "76561197960265729"
    make_steam(tmp_path, [], account="456")
    with pytest.raises(LookupError, match="several"):
        steam.find_cloudstorage(tmp_path / "Steam")
    assert steam.find_cloudstorage(tmp_path / "Steam", "456").parent.parent.name == "456"


def test_resolve_uses_tags_library_and_current_names():
    maps = registry.parse_text("A 01 -> Half-Life\nB -> Something (app 5)\nC -> app 6\n"
                               "Tool -> Not In Library\nNew -> Not Owned Yet\n")
    r = steam.resolve(maps, LIBRARY, {"77": "Tool"})
    assert r.wanted == {"70": "A 01", "5": "B", "6": "C", "77": "Tool"}
    assert [m.real_name for m in r.skipped] == ["Not Owned Yet"]
    assert not r.errors


def test_resolve_reports_ambiguous_and_conflicts():
    lib = LIBRARY + "- Half-Life: https://store.steampowered.com/app/71\n"
    r = steam.resolve(registry.parse_text("X -> Half-Life\nP 1 -> Portal 2\nP 2 -> Portal 2\n"), lib)
    assert any("several apps" in e for e in r.errors)
    assert any("two sort names" in e for e in r.errors)


def test_plan_and_apply_match_steam_format():
    store = steam.Store([entry("70", "Half Life 01"), entry("620", "Old Name"), entry("999", None)])
    plan = steam.make_plan(store, {"70": "Half Life 01", "220": "Half Life 02"}, clear_others=True)
    assert plan.same == 1 and plan.set == [("220", None, "Half Life 02")] and plan.clear == [("620", "Old Name")]
    new = steam.apply_plan(store, plan, now=42)
    assert new.entries[0] == entry("70", "Half Life 01")            # untouched, keeps version
    assert new.entries[1] == ["620", {"key": "620", "timestamp": 42, "is_deleted": True}]
    assert new.entries[2] == entry("999", None)                     # already removed: untouched
    assert new.entries[3] == ["220", {"key": "220", "timestamp": 42, "value": '{"sa":"Half Life 02"}'}]
    assert new.names() == {"70": "Half Life 01", "220": "Half Life 02"}


def test_reactivating_a_removed_entry():
    store = steam.Store([entry("999", None)])
    plan = steam.make_plan(store, {"999": "Back 01"}, clear_others=False)
    assert steam.apply_plan(store, plan, now=1).entries == [["999", {"key": "999", "timestamp": 1,
                                                                     "value": '{"sa":"Back 01"}'}]]


def test_apply_dry_run_changes_nothing(fake, capsys):
    cs, want, common, _ = fake
    before = (cs / steam.NAMESPACE).read_bytes()
    assert main(["steam", "apply", str(want), "--clean", *common]) == 0
    out = capsys.readouterr().out
    assert "1 to set, 1 to clear, 1 already right" in out and "Dry run" in out
    assert (cs / steam.NAMESPACE).read_bytes() == before


def test_apply_write_backup_queue_and_verify(fake, capsys):
    cs, want, common, tmp = fake
    (cs / steam.PENDING).write_text('["555"]', encoding="utf-8")
    assert main(["steam", "apply", str(want), "--clean", "--write", *common]) == 0
    raw = (cs / steam.NAMESPACE).read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf") and b", " not in raw and b": " not in raw
    assert steam.Store.load(cs).names() == {"70": "Half Life 01", "220": "Half Life 02"}
    assert json.loads((cs / steam.PENDING).read_text()) == ["555", "220", "620"]
    copies = list((tmp / "backups").iterdir())
    assert len(copies) == 1 and (copies[0] / steam.NAMESPACE).is_file()
    assert "Old Name" in (copies[0] / "previous-names.txt").read_text(encoding="utf-8")
    capsys.readouterr()
    # Steam has not uploaded yet
    assert main(["steam", "verify", str(want), "--clean", *common]) == 1
    assert "waiting to upload" in capsys.readouterr().out
    (cs / steam.PENDING).write_text("[]", encoding="utf-8")
    assert main(["steam", "verify", str(want), "--clean", *common]) == 0


def test_write_refuses_while_steam_runs(fake, monkeypatch, capsys):
    cs, want, common, _ = fake
    monkeypatch.setattr(steam, "steam_running", lambda: True)
    before = (cs / steam.NAMESPACE).read_bytes()
    assert main(["steam", "apply", str(want), "--write", *common]) == 1
    assert "Quit it completely" in capsys.readouterr().err
    assert (cs / steam.NAMESPACE).read_bytes() == before


def test_clear_and_export(fake, capsys, tmp_path):
    cs, _, common, _ = fake
    common = [c for c in common if c != "--library"][:2] + common[4:]
    assert main(["steam", "clear", "--write", *common]) == 0
    assert steam.Store.load(cs).names() == {}
    out = tmp_path / "now.txt"
    assert main(["steam", "export", "-o", str(out), "--steam-dir", str(tmp_path / "Steam")]) == 0
    assert out.read_text(encoding="utf-8").splitlines()[1:] == []


def test_export_round_trips_through_apply(fake, capsys, tmp_path):
    cs, _, common, _ = fake
    out = tmp_path / "now.txt"
    main(["steam", "export", "-o", str(out), "--steam-dir", str(tmp_path / "Steam")])
    assert "Half Life 01 -> app 70" in out.read_text(encoding="utf-8")
    capsys.readouterr()
    assert main(["steam", "verify", str(out), "--clean", *common]) == 0


WISHLIST = """# Wishlist
- Resident Evil 4: https://store.steampowered.com/app/2050650
- Resident Evil 0: https://store.steampowered.com/app/339340
- The Witcher 3: Wild Hunt: https://store.steampowered.com/app/292030
- Alan Wake: https://store.steampowered.com/app/108710
"""


def test_wishlist_order_uses_sort_names():
    maps = registry.parse_text("Resident Evil 00 -> Resident Evil 0\nResident Evil 04-2 -> Resident Evil 4\n")
    order = [e.title for e in wishlist.target_order(WISHLIST, maps)]
    assert order == ["Alan Wake", "Resident Evil 0", "Resident Evil 4", "The Witcher 3: Wild Hunt"]


def test_wishlist_check(tmp_path, capsys):
    w = tmp_path / "w.md"
    w.write_text(WISHLIST, encoding="utf-8")
    reg = tmp_path / "r.md"
    reg.write_text("Resident Evil 00 -> Resident Evil 0\n", encoding="utf-8")
    api = {"response": {"items": [{"appid": 108710, "priority": 1}, {"appid": 2050650, "priority": 2},
                                  {"appid": 339340, "priority": 3}, {"appid": 292030, "priority": 5},
                                  {"appid": 1, "priority": 6}]}}
    j = tmp_path / "api.json"
    j.write_text(json.dumps(api), encoding="utf-8")
    assert main(["wishlist", "check", str(w), "--registry", str(reg), "--json", str(j)]) == 1
    out = capsys.readouterr().out
    assert "Resident Evil 0: position 3 -> 2" in out and "extra    app 1" in out and "gaps" in out
    api["response"]["items"] = [{"appid": a, "priority": p} for p, a in
                                enumerate([108710, 339340, 2050650, 292030], 1)]
    j.write_text(json.dumps(api), encoding="utf-8")
    assert main(["wishlist", "check", str(w), "--registry", str(reg), "--json", str(j)]) == 0
    assert "OK: the 4 games" in capsys.readouterr().out


def test_wishlist_check_priority_zero_is_shown_last():
    order = [wishlist.Entry("1", "A", None), wishlist.Entry("2", "B", None), wishlist.Entry("3", "C", None)]
    c = wishlist.check(order, {"1": 1, "2": 2, "3": 0})
    assert c.ok and not c.misplaced and not c.gaps
    assert [e.title for e in c.unranked] == ["C"]
    c = wishlist.check(order, {"1": 0, "2": 1, "3": 2})
    assert [(want, e.title, now) for want, e, now in c.misplaced] == [(1, "A", 3), (2, "B", 1), (3, "C", 2)]


def test_registry_folder_comes_first_on_windows(monkeypatch, tmp_path):
    monkeypatch.setattr(steam.platform, "system", lambda: "Windows")
    monkeypatch.setattr(steam, "registry_steam_paths", lambda: [tmp_path / "Games" / "Steam"])
    roots = steam.steam_roots()
    assert roots[0] == tmp_path / "Games" / "Steam"
    assert Path("C:/Program Files (x86)/Steam") in roots


def test_registry_lookup_never_fails():
    # Real registry on Windows, nothing elsewhere: either way a list of paths.
    assert all(isinstance(p, Path) for p in steam.registry_steam_paths())


def test_write_is_atomic(fake, monkeypatch):
    cs, *_ = fake
    before = (cs / steam.NAMESPACE).read_bytes()
    store = steam.Store.load(cs)
    plan = steam.make_plan(store, {"70": "Half Life 01-1"}, clear_others=False)
    new = steam.apply_plan(store, plan, now=1)

    def crash(*_):
        raise OSError("disk full")
    monkeypatch.setattr(steam.os, "replace", crash)
    with pytest.raises(OSError):
        steam.write(cs, new, plan)
    assert (cs / steam.NAMESPACE).read_bytes() == before
    assert not list(cs.glob("*.tmp"))

    monkeypatch.undo()
    steam.write(cs, new, plan)
    assert steam.Store.load(cs).names()["70"] == "Half Life 01-1"
    assert "70" in steam.pending(cs)
    assert not list(cs.glob("*.tmp"))
