"""steam-sort: deterministic helpers for Steam library sort names."""

from __future__ import annotations

import argparse
import sys

from . import __version__, codes, registry, skill, validate
from .order import compare, display_key, sort_key
from .prefix import normalize_prefix


def _read_text(path: str | None) -> str:
    return sys.stdin.read() if path in (None, "-") else open(path, encoding="utf-8").read()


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
    print(normalize_prefix(a.title, a.lang))
    return 0


def cmd_make(a) -> int:
    prefix = a.prefix if a.raw else normalize_prefix(a.prefix, a.lang)
    print(codes.build(prefix, a.code, level=a.level, group=a.group))
    return 0


def cmd_parse(a) -> int:
    for name in a.names:
        p = codes.parse(name)
        kind = "main line" if p.level == 0 and p.code else ("group level %d" % p.level if p.level else "standalone")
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
    library = registry.load_names(a.library) if a.library else None
    p = validate.plan(names, library, ignore_articles=not a.keep_articles)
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
                open(a.output, "w", encoding="utf-8", newline="\n").write(text)
                print(f"wrote {a.output}")
            else:
                sys.stdout.write(text)
    except (FileExistsError, ValueError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="steam-sort", description=__doc__)
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sort", help="sort names (one per line) the way Steam does")
    s.add_argument("file", nargs="?", help="file, or - / omitted for stdin")
    s.add_argument("--official", action="store_true", help="names are official titles: skip leading The/A")
    s.add_argument("--mappings", action="store_true", help="lines are 'sort name -> real name'")
    s.set_defaults(func=cmd_sort)

    s = sub.add_parser("compare", help="compare two names and say if Steam's order is reliable")
    s.add_argument("a"); s.add_argument("b")
    s.set_defaults(func=cmd_compare)

    s = sub.add_parser("prefix", help="normalize a franchise title into a prefix")
    s.add_argument("title")
    s.add_argument("--lang", default="en", help="language for '&' (en, es, fr, de, it, pt)")
    s.set_defaults(func=cmd_prefix)

    s = sub.add_parser("make", help="build a sort name from prefix + code")
    s.add_argument("prefix")
    s.add_argument("code", nargs="?", help="e.g. 03, 02-1, 04.5, 01-0, 01-03, 10-1+2")
    s.add_argument("--level", type=int, default=0, help="dots after the prefix (1 = sub-series, 2 = spin-offs ...)")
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
    s.add_argument("registry"); s.add_argument("proposal")
    s.set_defaults(func=cmd_diff)

    s = sub.add_parser("plan", help="step 3: can a saga keep its official names?")
    s.add_argument("file", nargs="?", help="official titles in intended order (stdin if omitted)")
    s.add_argument("--library", help="optional list of every title in the library")
    s.add_argument("--keep-articles", action="store_true", help="do not skip leading The/A")
    s.set_defaults(func=cmd_plan)

    s = sub.add_parser("skill", help="install the agent skill in Claude, Codex, Gemini, Copilot, Cursor ... or export it",
                       description="install: copy the skill where an AI tool looks for it.  "
                                   "zip: package for Claude.ai / ChatGPT uploads.  "
                                   "prompt: one Markdown file for GPTs, Gems and Projects.")
    s.add_argument("action", choices=["install", "uninstall", "where", "zip", "prompt"])
    s.add_argument("--for", dest="target", default="all", choices=skill.TARGETS,
                   help="AI tool (default: all = Claude, Codex/Cursor, Gemini and Copilot folders)")
    s.add_argument("--project", metavar="DIR", help="install into this project instead of your user folder")
    s.add_argument("--force", action="store_true", help="replace an existing copy (to update)")
    s.add_argument("-o", "--output", help="file to write (zip / prompt)")
    s.set_defaults(func=cmd_skill)

    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
