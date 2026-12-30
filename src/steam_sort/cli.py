"""steam-sort: deterministic helpers for Steam library sort names."""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
import time

from . import __version__, appcache, codes, registry, skill, steam, updates, validate, wishlist
from .order import compare, display_key, sort_key
from .prefix import normalize_prefix


def _read_text(path: str | None) -> str:
    if path in (None, "-"):
        return sys.stdin.read()
    with open(path, encoding="utf-8") as f:
        return f.read()


def _read_lines(path: str | None) -> list[str]:
    """Names, one per line; '#' comments, bullets and store links are ignored."""
    return registry.names_from_text(_read_text(path))


def cmd_sort(a) -> int:
    if a.mappings:
        maps = registry.parse_text(_read_text(a.file))
        for m in sorted(maps, key=lambda m: sort_key(m.sort_name)):
            print(f"{m.sort_name} -> {m.real_name}")
        return 0
    lines = _read_lines(a.file)
    key = (lambda n: display_key(n, True)) if a.official else sort_key
    for n in sorted(lines, key=key):
        print(n)
    return 0


def cmd_compare(a) -> int:
    c = compare(a.a, a.b)
    first, second = (a.a, a.b) if c.order <= 0 else (a.b, a.a)
    print(f"{first!r}  <  {second!r}" if c.order else "equal")
    print("reliable" if c.reliable else f"UNRELIABLE ({c.reason})")
    return 0 if c.reliable else 2


def cmd_prefix(a) -> int:
    prefix = normalize_prefix(a.title, a.lang)
    if not prefix:
        print(f"error: {a.title!r} has no letters or digits to make a prefix from; choose one by hand", file=sys.stderr)
        return 1
    print(prefix)
    return 0


def cmd_make(a) -> int:
    prefix = a.prefix if a.raw else normalize_prefix(a.prefix, a.lang)
    if not prefix.strip():
        print(f"error: {a.prefix!r} has no letters or digits to make a prefix from; choose one by hand", file=sys.stderr)
        return 1
    print(codes.build(prefix, a.code, level=a.level, group=a.group))
    return 0


def cmd_parse(a) -> int:
    for name in a.names:
        p = codes.parse(name)
        kind = "main line" if p.code and not p.group else (f"group level {p.level}" if p.level else "standalone")
        print(f"{name!r}: prefix={p.prefix!r} {kind}" + (f" group={p.group!r}" if p.group else "") + (f" code={p.code}" if p.code else ""))
    return 0


def _report(issues) -> int:
    for i in issues:
        print(i)
    errors = sum(i.level == "error" for i in issues)
    warnings = len(issues) - errors
    print(f"{errors} error(s), {warnings} warning(s)" if issues else "OK: no issues found")
    return 1 if errors else 0


def cmd_check(a) -> int:
    maps = registry.load(a.file)
    library = registry.load_names(a.library) if a.library else None
    print(f"{len(maps)} mappings read")
    return _report(validate.check(maps, library))


def cmd_diff(a) -> int:
    return _report(validate.diff(registry.load(a.registry), registry.load(a.proposal)))


def cmd_plan(a) -> int:
    names = _read_lines(a.file)
    if not names:
        print("error: no titles given", file=sys.stderr)
        return 1
    library = registry.load_names(a.library) if a.library else None
    p = validate.plan(names, library, ignore_articles=not a.keep_articles,
                      main_line=not a.no_main_line)
    print("Steam order:")
    for n in p.steam_order:
        print(f"  {n}")
    for x, y, why in p.unreliable:
        print(f"UNRELIABLE  {x!r} vs {y!r}: {why}")
    if not p.in_order:
        print("Steam order differs from the intended order.")
    for n in p.intruders:
        print(f"INTRUDER    {n!r} lands inside the saga")
    print("Verdict: keep the official names" if p.keep_official else "Verdict: rename the whole saga")
    return 0 if p.keep_official else 3


def cmd_skill(a) -> int:
    try:
        if a.action == "install":
            for d in skill.install(a.target, a.project, a.force):
                print(f"installed  {d}")
            print("Restart your AI tool (or open a new session) so it picks up the skill.")
        elif a.action == "uninstall":
            gone = skill.uninstall(a.target, a.project)
            for d in gone:
                print(f"removed    {d}")
            if not gone:
                print("nothing to remove")
        elif a.action == "where":
            for d in skill.destinations(a.target, a.project):
                print(d)
        elif a.action == "zip":
            out = skill.make_zip(a.output or f"{skill.SKILL_NAME}.zip")
            print(f"wrote {out}  (upload it in Claude.ai or ChatGPT: see docs/install.md)")
        elif a.action == "prompt":
            text = skill.prompt_text()
            if a.output:
                with open(a.output, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                print(f"wrote {a.output}")
            else:
                sys.stdout.write(text)
    except (FileExistsError, ValueError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def cmd_update_check(a) -> int:
    try:
        latest = updates.fetch_latest()
    except (OSError, ValueError) as e:
        print(f"error: could not check for updates: {e}", file=sys.stderr)
        return 1
    new = updates.parse(latest)
    print(f"latest version: {latest}")
    rows = [("steam-sort CLI", __version__)]
    rows += [(str(d), v) for d, v in updates.installed_skills()]
    old = False
    for what, version in rows:
        outdated = version is None or updates.parse(version) < new
        old |= outdated
        print(f"{'UPDATE' if outdated else 'ok':<7} {version or 'older':<8} {what}")
    if old:
        print(f"Nothing was changed. How to update: {updates.GUIDE_URL}")
    return 2 if old else 0


def _cloudstorage(a):
    return steam.find_cloudstorage(a.steam_dir, a.account)


def _show_plan(plan, real) -> None:
    for k, old, new in plan.set:
        what = f"{old}  =>  {new}" if old else f"(none)  =>  {new}"
        print(f"  set    {real.get(k, 'app ' + k)} (app {k}): {what}")
    for k, old in plan.clear:
        print(f"  clear  app {k}: {old}")
    print(f"{len(plan.set)} to set, {len(plan.clear)} to clear, {plan.same} already right")


def _cache(cs):
    """Steam's app cache next to ``cs``, or None (with a note) if it cannot be read."""
    try:
        return appcache.load(appcache.steam_folder(cs))
    except (OSError, ValueError, IndexError) as e:
        print(f"note     could not read Steam's app cache ({e}); only the library list is used")
        return None


def _info(a, cs) -> int:
    if not a.file:
        print("error: give a game name or app id", file=sys.stderr)
        return 1
    cache = _cache(cs)
    found = cache.find(a.file) if cache else []
    if not found:
        print(f"'{a.file}' is not in Steam's app cache (open its store page or library entry once in Steam)")
        return 1
    licensed = cache.licensed()
    names = steam.Store.load(cs).names()
    for app in found:
        when = time.strftime("%Y-%m-%d", time.gmtime(app.released)) if app.released else "unknown"
        mature = ", ".join(appcache.DESCRIPTORS.get(d, f"descriptor {d}") for d in app.descriptors) or "none"
        print(f"{app.name} (app {app.app})")
        print(f"  type      {app.type or 'unknown'}")
        print(f"  released  {when}")
        print(f"  licence   {'yes (a known package grants it)' if app.app in licensed else 'no known package'}")
        print(f"  mature    {mature}")
        if app.adult:
            print("  adult     yes: Steam marks it Adult Only Sexual Content")
        print(f"  sort name {names.get(app.app, '(none)')}")
    return 0


def cmd_steam(a) -> int:
    try:
        cs = _cloudstorage(a)
    except LookupError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    store = steam.Store.load(cs)
    names = store.names()
    if a.action == "where":
        print(f"folder   {cs}")
        print(f"account  {steam.account_id(cs)}  (SteamID64 {steam.steamid64(steam.account_id(cs))})")
        print(f"names    {len(names)} active, {store.deleted()} removed")
        q = steam.pending(cs)
        version = steam.namespace_version(cs)
        print(f"upload   {'nothing pending' if not q else f'{len(q)} change(s) waiting for Steam to start'}"
              + (f" (version {version})" if version else ""))
        running = steam.steam_running()
        print(f"steam    {'running' if running else 'closed' if running is False else 'unknown'}")
        return 0
    if a.action == "info":
        return _info(a, cs)
    if a.action == "export":
        lines = [f"{sa} -> app {k}" for k, sa in sorted(names.items(), key=lambda kv: sort_key(kv[1]))]
        text = "# Sort names currently in Steam (sort name -> app id)\n" + "".join(line + "\n" for line in lines)
        if a.output:
            with open(a.output, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print(f"wrote {len(lines)} sort names to {a.output}")
        else:
            sys.stdout.write(text)
        return 0

    # apply / clear / verify need the wanted names
    if a.action == "clear":
        res = steam.Resolved()
    else:
        if not a.file:
            print("error: give the 'sort name -> real name' file", file=sys.stderr)
            return 1
        lib = _read_text(a.library) if a.library else None
        cache = _cache(cs)
        res = steam.resolve(registry.parse_text(_read_text(a.file)), lib, names,
                            cache.owned_ids() if cache else None)
        if res.cached:
            print(f"found    {len(res.cached)} game(s) only in Steam's own cache (newer than the library list?):")
            for m, app in res.cached:
                print(f"           line {m.line}: {m.real_name} (app {app})")
        if res.skipped:
            print(f"skipped  {len(res.skipped)} game(s) not found in the library list or in Steam "
                  "(not owned yet?):")
            for m in res.skipped:
                print(f"           line {m.line}: {m.real_name}")
        for e in res.errors:
            print(f"ERROR   {e}")
        if res.errors:
            print(f"{len(res.errors)} name(s) could not be matched to a game; nothing was changed")
            return 1
    clear_others = a.action == "clear" or a.clean

    if a.action == "verify":
        plan = steam.make_plan(store, res.wanted, clear_others)
        q = steam.pending(cs)
        if plan:
            _show_plan(plan, res.real)
            print("NOT OK: Steam does not have exactly these names")
            return 1
        if q:
            print(f"Names are right, but {len(q)} change(s) are still waiting to upload: "
                  "start Steam and wait a minute")
            return 1
        version = steam.namespace_version(cs)
        print(f"OK: {len(res.wanted)} sort names in Steam, all uploaded" + (f" (version {version})" if version else ""))
        return 0

    plan = steam.make_plan(store, res.wanted, clear_others)
    _show_plan(plan, res.real)
    if not plan:
        print("Nothing to change.")
        return 0
    if not a.write:
        print("Dry run: nothing was written. Add --write (with Steam closed) to apply.")
        return 0
    running = steam.steam_running()
    if running:
        print(f"error: {steam.running_note()}", file=sys.stderr)
        return 1
    if running is None and not a.force:
        print("error: could not tell whether Steam is running; close it and add --force", file=sys.stderr)
        return 1
    copy = steam.backup(cs, a.backup_dir)
    log = [f"{res.real.get(k, 'app ' + k)} (app {k}): {old}" for k, old, _ in plan.set if old]
    log += [f"app {k}: {old}  (cleared)" for k, old in plan.clear]
    (copy / "previous-names.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    steam.write(cs, steam.apply_plan(store, plan), plan)
    print(f"backup   {copy}")
    print(f"written  {len(plan.keys)} change(s). Now start Steam, wait a minute, then run "
          "'steam-sort steam verify' with the same file.")
    return 0


def cmd_wishlist(a) -> int:
    maps = registry.parse_text(_read_text(a.registry)) if a.registry else []
    order = wishlist.target_order(_read_text(a.file), maps)
    if a.action == "order":
        for i, e in enumerate(order, 1):
            print(f"{i:>4}  {e.title}" + (f"   [{e.sort_name}]" if e.sort_name else ""))
        return 0
    try:
        if a.json:
            current = wishlist.positions(json.loads(_read_text(a.json)))
        else:
            sid = a.steamid
            if not sid:
                sid = steam.steamid64(steam.account_id(steam.find_cloudstorage(a.steam_dir, a.account)))
            current = wishlist.fetch(sid)
    except (LookupError, OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    c = wishlist.check(order, current)
    for want, e, now in c.misplaced:
        print(f"  move   {e.title}: position {now} -> {want}")
    for e in c.missing:
        print(f"  missing  {e.title} (app {e.app}) is not on the wishlist")
    for app in c.extra:
        print(f"  extra    app {app} is on the wishlist but not in the list")
    if c.gaps:
        print("  note   Steam's positions have gaps (games were removed); moving any game and back renumbers them")
    if c.unranked:
        names = ", ".join(e.title for e in c.unranked)
        print(f"  note   not ranked yet (position 0, shown last): {names}. Typing the last position on them "
              "does nothing: put one at a position, then move the game that should be there onto it")
    if c.ok:
        print(f"OK: the {len(order) - len(c.missing)} games are in the right order")
        return 0
    print(f"{len(c.misplaced)} out of place, {len(c.missing)} missing, {len(c.extra)} extra")
    return 1


def _level(text: str) -> int:
    n = int(text)
    if n < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return n


def _safe_output() -> None:
    # A Windows console or a redirected file may use a code page that has no
    # room for every title (Japanese, ™ ...): print a replacement, never crash.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(errors="replace")


def main(argv=None) -> int:
    _safe_output()
    ap = argparse.ArgumentParser(prog="steam-sort", description=__doc__)
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sort", help="sort names (one per line) the way Steam does")
    s.add_argument("file", nargs="?", help="file, or - / omitted for stdin")
    s.add_argument("--official", action="store_true", help="names are official titles: skip leading The/A")
    s.add_argument("--mappings", action="store_true", help="lines are 'sort name -> real name'")
    s.set_defaults(func=cmd_sort)

    s = sub.add_parser("compare", help="compare two names and say if Steam's order is reliable")
    s.add_argument("a")
    s.add_argument("b")
    s.set_defaults(func=cmd_compare)

    s = sub.add_parser("prefix", help="normalize a franchise title into a prefix")
    s.add_argument("title")
    s.add_argument("--lang", default="en", help="language for '&' (en, es, fr, de, it, pt)")
    s.set_defaults(func=cmd_prefix)

    s = sub.add_parser("make", help="build a sort name from prefix + code")
    s.add_argument("prefix")
    s.add_argument("code", nargs="?", help="e.g. 03, 02-1, 04.5, 01-0, 01-03, 10-1+2")
    s.add_argument("--level", type=_level, default=0, help="dots after the prefix (1 = sub-series, 2 = spin-offs ...)")
    s.add_argument("--group", help="sub-series or spin-off title")
    s.add_argument("--lang", default="en")
    s.add_argument("--raw", action="store_true", help="use the prefix as given, without normalizing")
    s.set_defaults(func=cmd_make)

    s = sub.add_parser("parse", help="explain the parts of sort names")
    s.add_argument("names", nargs="+")
    s.set_defaults(func=cmd_parse)

    s = sub.add_parser("check", help="validate a 'sort name -> real name' list")
    s.add_argument("file")
    s.add_argument("--library", help="optional list of every title in the library, to catch sagas split by other games")
    s.set_defaults(func=cmd_check)

    s = sub.add_parser("diff", help="compare a proposal with the fixed registry")
    s.add_argument("registry")
    s.add_argument("proposal")
    s.set_defaults(func=cmd_diff)

    s = sub.add_parser("plan", help="step 3: can a saga keep its official names?")
    s.add_argument("file", nargs="?", help="official titles in intended order (stdin if omitted)")
    s.add_argument("--library", help="optional list of every title in the library")
    s.add_argument("--keep-articles", action="store_true", help="do not skip leading The/A")
    s.add_argument("--no-main-line", action="store_true",
                   help="a brand without a main line: only check that its games stay together, in any order")
    s.set_defaults(func=cmd_plan)

    s = sub.add_parser("skill", help="install the agent skill in Claude, Codex, Antigravity, OpenCode, Copilot, Cursor ... or export it",
                       description="install: copy the skill where an AI tool looks for it.  "
                                   "zip: package for Claude.ai / ChatGPT uploads.  "
                                   "prompt: one Markdown file for ChatGPT Projects and any chat AI.")
    s.add_argument("action", choices=["install", "uninstall", "where", "zip", "prompt"])
    s.add_argument("--for", dest="target", default="all", choices=skill.TARGETS,
                   help="AI tool (default: all = the Claude, shared .agents, Gemini and Copilot folders)")
    s.add_argument("--project", metavar="DIR", help="install into this project instead of your user folder")
    s.add_argument("--force", action="store_true", help="replace an existing copy (to update)")
    s.add_argument("-o", "--output", help="file to write (zip / prompt)")
    s.set_defaults(func=cmd_skill)

    s = sub.add_parser("update-check", help="is there a newer version of the CLI or the skill?",
                       description="Compare the CLI and the skill folders in your user folder with the "
                                   "latest version on GitHub. It only tells you; it installs nothing. "
                                   "Exit code: 0 up to date, 2 update available, 1 could not check.")
    s.set_defaults(func=cmd_update_check)

    s = sub.add_parser("steam", help="read or write the sort names in your Steam folder (Steam closed)",
                       description="Work with the sort names stored in Steam's own files. "
                                   "Only 'apply --write' and 'clear --write' change anything, and they "
                                   "make a backup first. See docs/apply-in-steam.md.")
    s.add_argument("action", choices=["where", "export", "info", "apply", "clear", "verify"],
                   help="where: show the file and its state; export: list current names; "
                        "info: what Steam's cache knows about a game (type, release, mature content); "
                        "apply: set the names from a file; clear: remove every sort name; "
                        "verify: check Steam has exactly the names of a file")
    s.add_argument("file", nargs="?", help="'sort name -> real name' file (apply, verify); "
                                           "game name or app id (info)")
    s.add_argument("--library", help="list with store links ('Title: https://store.steampowered.com/app/N') "
                                     "to find each game's app id")
    s.add_argument("--clean", action="store_true",
                   help="apply/verify: also remove every sort name that is not in the file")
    s.add_argument("--write", action="store_true", help="really write (otherwise it is a dry run)")
    s.add_argument("--force", action="store_true", help="write even if it cannot tell whether Steam is running")
    s.add_argument("--backup-dir", help="where to put the backup (default: ~/steam-sort-backups)")
    s.add_argument("--steam-dir", help="Steam folder, if it is not in the usual place")
    s.add_argument("--account", help="account id (userdata folder name) if there are several")
    s.add_argument("-o", "--output", help="export: file to write")
    s.set_defaults(func=cmd_steam)

    s = sub.add_parser("wishlist", help="order the wishlist like the library, and check it",
                       description="order: the position each wishlist game should get. "
                                   "check: compare with your real wishlist (public API).")
    s.add_argument("action", choices=["order", "check"])
    s.add_argument("file", help="wishlist with store links ('Title: https://store.steampowered.com/app/N')")
    s.add_argument("--registry", help="'sort name -> real name' file with the sort names to use")
    s.add_argument("--steamid", help="check: SteamID64 (default: taken from your Steam folder)")
    s.add_argument("--json", help="check: saved GetWishlist API response instead of downloading it")
    s.add_argument("--steam-dir", help=argparse.SUPPRESS)
    s.add_argument("--account", help=argparse.SUPPRESS)
    s.set_defaults(func=cmd_wishlist)

    a = ap.parse_args(argv)
    try:
        return a.func(a)
    except BrokenPipeError:
        # Output piped into 'head' or similar, which stopped reading: not an error.
        # Point stdout at the null device so Python's final flush does not fail too.
        with contextlib.suppress(OSError, ValueError):
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    except (OSError, ValueError) as e:
        # Missing files, bad codes, unreadable Steam files: one clear line, no traceback.
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
