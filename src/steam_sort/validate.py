"""Deterministic checks on a list of sort names."""

from __future__ import annotations

import itertools
import os
import re
from collections import defaultdict
from dataclasses import dataclass

from . import codes
from .order import clean, compare, display_key, sort_key, strip_article
from .prefix import normalize_prefix
from .registry import Mapping, match_key


@dataclass(frozen=True)
class Issue:
    level: str  # "error" | "warning"
    message: str

    def __str__(self) -> str:
        return f"{self.level.upper():7} {self.message}"


_APP_TAG = re.compile(r"\s*\(app \d+\)$", re.IGNORECASE)
_LOOSE_TAIL = re.compile(r"^(?P<head>.+?) (?P<tail>\d[\d.\-+a-z]*)$")
_TITLE_NUMBER = re.compile(r"(?:\d| in| and)$", re.IGNORECASE)


def _code_issues(m: Mapping, parsed: codes.SortName) -> list[Issue]:
    issues = []
    target = parsed.group if parsed.level else m.sort_name
    if parsed.code is None and target:
        t = _LOOSE_TAIL.match(target)
        if t and len(t["tail"]) == 1 and _TITLE_NUMBER.search(t["head"]):
            pass  # "3 in 1", "v5 1": the digit belongs to the title.
        elif t and not re.fullmatch(r"\d{2}\S*", t["tail"]) and len(t["tail"]) == 1:
            issues.append(Issue("warning", f"line {m.line}: {m.sort_name!r} ends in a one-digit number; pillar codes use two digits ({t['tail'].zfill(2)})"))
        elif t and re.fullmatch(r"\d{2}(?:[.\-]\S*)?", t["tail"]):
            # Only tails shaped like a code (05, 05-1, 05.5 ...). Longer numbers
            # such as years ("USA 2020", "Metro 2033") are part of the title.
            try:
                codes.Code.parse(t["tail"])
            except ValueError as e:
                issues.append(Issue("error", f"line {m.line}: {m.sort_name!r}: {e}"))
    return issues


def check(mappings: list[Mapping], library: list[str] | None = None) -> list[Issue]:
    issues: list[Issue] = []
    parsed = {m: codes.parse(m.sort_name) for m in mappings}

    # 1. Duplicates
    seen: dict[str, Mapping] = {}
    for m in mappings:
        k = clean(m.sort_name).casefold()
        if k in seen:
            issues.append(Issue("error", f"line {m.line}: sort name {m.sort_name!r} repeats line {seen[k].line}"))
        seen[k] = m
    real_seen: dict[str, Mapping] = {}
    for m in mappings:
        k = match_key(m.real_name)
        if k in real_seen and real_seen[k].sort_name != m.sort_name:
            issues.append(Issue("error", f"line {m.line}: {m.real_name!r} already mapped on line {real_seen[k].line}; tell the apps apart with '(app <id>)'"))
        real_seen[k] = m

    # 2. Code syntax
    for m in mappings:
        issues += _code_issues(m, parsed[m])

    # 3. Prefix spelling must be identical across a saga
    by_norm: dict[str, set[str]] = defaultdict(set)
    sagas: dict[str, list[Mapping]] = defaultdict(list)
    for m, p in parsed.items():
        if p.code is None and p.level == 0:
            continue  # standalone official-looking name, not part of a saga
        by_norm[normalize_prefix(p.prefix, drop_article=False).casefold()].add(p.prefix)
        sagas[p.prefix].append(m)
    for spellings in by_norm.values():
        if len(spellings) > 1:
            issues.append(Issue("error", "same saga written differently: " + ", ".join(sorted(spellings))))

    # A pillar has two digits: "Saga 100" sorts before "Saga 11"
    for m, p in parsed.items():
        t = _LOOSE_TAIL.match(m.sort_name)
        if p.code is None and p.level == 0 and t and re.fullmatch(r"\d{3}", t["tail"]) and t["head"] in sagas:
            issues.append(Issue("warning", f"line {m.line}: {m.sort_name!r} has a three-digit number, which Steam sorts among the two-digit ones; number it by release"))

    # 4. Slot clashes inside each line (main line and every sub-series)
    for prefix, items in sagas.items():
        slots: dict[tuple, list[codes.Code]] = defaultdict(list)
        lines: dict[tuple, str] = {}
        for m in items:
            p = parsed[m]
            if p.code:
                line = (p.level, (p.group or "").casefold())
                lines[line] = prefix + "." * p.level + (f" {p.group}" if p.group else "")
                slots[(line, p.code.slot)].append(p.code)
        for (line, _), group in slots.items():
            where = lines[line]
            # A pack (01-03) may sit next to the games it contains.
            cs = [c for c in group if c.range_end is None]
            bare = [c for c in cs if c.sub is None]
            if bare and len(cs) > 1:
                issues.append(Issue("error", f"{where}: {bare[0]} has no suffix but shares its pillar with " + ", ".join(str(c) for c in cs if c is not bare[0]) + "; number them -1, -2 ..."))
            if any(c.sub == 0 for c in cs) and bare:
                issues.append(Issue("error", f"{where}: pillar {bare[0]} has a -0 entry, so the main game must be -1"))
        # 5. Group levels must not skip (., then .., then ...)
        levels = sorted({parsed[m].level for m in items if parsed[m].level})
        if levels and levels != list(range(1, levels[-1] + 1)):
            issues.append(Issue("warning", f"{prefix}: group levels {levels} skip a level; use ., .., ... without gaps"))

    # 6. Each saga must stay together in Steam's order
    issues += _contiguity(mappings, parsed, sagas, library or [])
    return issues


def _contiguity(mappings, parsed, sagas, library) -> list[Issue]:
    renamed = {_real_key(m.real_name) for m in mappings}
    rows = [(sort_key(m.sort_name), parsed[m].prefix if parsed[m].prefix in sagas else None, m.sort_name) for m in mappings]
    rows += [(display_key(n), None, n) for n in library if match_key(n) not in renamed]
    rows.sort(key=lambda r: r[0])
    issues = []
    span: dict[str, tuple[int, int]] = {}
    for i, r in enumerate(rows):
        if r[1] is not None:
            span[r[1]] = (span.get(r[1], (i, i))[0], i)
    for prefix in sagas:
        first, last = span[prefix]
        intruders = [r[2] for r in rows[first:last + 1] if r[1] != prefix]
        if intruders:
            more = f" and {len(intruders) - 5} more" if len(intruders) > 5 else ""
            issues.append(Issue("error", f"{prefix}: saga is split in Steam's order by "
                                + ", ".join(repr(x) for x in intruders[:5]) + more
                                + (_dot_hint(prefix) if len(intruders) > len(sagas[prefix]) else _glue_hint(prefix, intruders))))
    return issues


def _real_key(real_name: str) -> str:
    return match_key(_APP_TAG.sub("", real_name.strip()))


def _dot_hint(prefix: str) -> str:
    """With more neighbours than games, it is the saga that moves."""
    return (f"; they are more than the games of the saga: start its main line with a dot ('{prefix}. 01') "
            "and give each group one dot more, and no other game changes")


def _glue_hint(prefix: str, intruders: list[str]) -> str:
    """How to move an unrelated title that starts with the saga's prefix behind it."""
    for name in intruders:
        text = normalize_prefix(name)
        if text.casefold().startswith(prefix.casefold() + " "):
            glued = prefix + text[len(prefix) + 1:]
            return (f"; if a game is not part of the saga, write its name without the space after "
                    f"{prefix!r} ({glued!r} -> {name}) and it goes right behind the saga")
    return ""


@dataclass
class Plan:
    steam_order: list[str]
    unreliable: list[tuple[str, str, str]]
    in_order: bool
    intruders: list[str]

    @property
    def keep_official(self) -> bool:
        return self.in_order and not self.unreliable and not self.intruders


def plan(intended: list[str], library: list[str] | None = None, ignore_articles: bool = True,
         main_line: bool = True) -> Plan:
    """Step 3 of the algorithm: can a saga keep its official names?

    ``intended`` is the saga in the order it should appear (main line in
    order, versions by release, demos before their game, tools after).

    With ``main_line=False`` (a brand whose games have no order of their own)
    only staying together matters, so the order inside the group is not judged.
    """
    def key(n):
        return display_key(n, ignore_articles)

    if not intended:
        return Plan([], [], True, [])
    steam = sorted(intended, key=key)
    if not main_line:
        return _plan_together(steam, library or [], ignore_articles)
    unreliable = []
    for a, b in itertools.pairwise(steam):
        c = compare(_strip(a, ignore_articles), _strip(b, ignore_articles))
        if not c.reliable:
            unreliable.append((a, b, c.reason))
        elif c.order == 0:
            unreliable.append((a, b, "same title: only a sort name can order them"))
        elif sign := _decided_by_mark(a, b):
            unreliable.append((a, b, f"decided by {sign!r}"))
    intruders = []
    if library:
        own = {match_key(n) for n in intended}
        lo, hi = key(steam[0]), key(steam[-1])
        intruders = [n for n in library if match_key(n) not in own and lo < key(n) < hi]
    return Plan(steam, unreliable, steam == list(intended), intruders)


def _decided_by_mark(a: str, b: str) -> str:
    """The trademark sign or curly apostrophe where two titles as written part, if any.

    Names are compared without them, but Steam sorts the title with them:
    ``Brand™ 2`` against ``Brand Begins``, ``Don’t Touch`` against ``Don't Touch 2``.
    """
    x, y = (re.sub(r"^(the|a) ", "", n.casefold()) for n in (a, b))
    pair = next(((c, d) for c, d in zip(x, y, strict=False) if c != d), ())
    return next((c for c in pair if c in "™®©‘’"), "")


def _plan_together(steam: list[str], library: list[str], ignore_articles: bool) -> Plan:
    """Can another title land between the first and the last game of a brand?"""
    own = {match_key(n) for n in steam}
    names = [_strip(n, ignore_articles) for n in steam]
    shared = os.path.commonprefix([n.casefold() for n in names])
    lo, hi = display_key(steam[0], ignore_articles), display_key(steam[-1], ignore_articles)
    unreliable, intruders = [], []
    for n in library:
        other = _strip(n, ignore_articles)
        # Without the shared beginning, a title sorts before or after them all.
        if match_key(n) in own or not other.casefold().startswith(shared):
            continue
        if lo < display_key(n, ignore_articles) < hi:
            intruders.append(n)
            continue
        for title, name in zip(steam, names, strict=True):
            c = compare(name, other)
            if not c.reliable:
                unreliable.append((title, n, c.reason))
                break
    return Plan(steam, unreliable, True, intruders)


def _strip(name: str, ignore_articles: bool) -> str:
    name = _APP_TAG.sub("", name)
    return strip_article(name) if ignore_articles else clean(name)


def diff(registry: list[Mapping], proposal: list[Mapping]) -> list[Issue]:
    """Differences between a proposal and the fixed registry (registry wins)."""
    reg = {match_key(m.real_name): m for m in registry}
    issues = []
    for m in proposal:
        r = reg.get(match_key(m.real_name))
        if r and r.sort_name != m.sort_name:
            issues.append(Issue("error", f"{m.real_name!r}: proposal {m.sort_name!r} but registry fixes {r.sort_name!r} (line {r.line})"))
    reg_names = {clean(m.sort_name).casefold(): m for m in registry}
    for m in proposal:
        r = reg_names.get(clean(m.sort_name).casefold())
        if r and match_key(r.real_name) != match_key(m.real_name):
            issues.append(Issue("error", f"{m.sort_name!r} is taken in the registry by {r.real_name!r} (line {r.line})"))
    return issues
