"""Read ``sort name -> real name`` mapping files.

Accepted input: plain text or Markdown. If the text has fenced code blocks,
only lines inside them are read (prose can explain the decisions); otherwise
every line containing `` -> `` is a mapping.
Real names are matched ignoring ™ ® © and typographic apostrophes, and
case-insensitively.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .order import clean, squash

ARROW = " -> "

# A bullet or a heading needs a space after its sign: "-KLAUS-" and
# "#KILLALLZOMBIES" are titles.
_BULLET = re.compile(r"^[-*]\s+")
_COMMENT = re.compile(r"^#+(?:\s|$)")
_RULE = re.compile(r"^([-*_])\1{2,}$")


@dataclass(frozen=True)
class Mapping:
    sort_name: str
    real_name: str
    line: int


def split_lines(text: str) -> list[str]:
    """Lines of a file. Unlike ``str.splitlines``, a U+2028 inside a title is not a new line."""
    return re.split(r"\r\n|\r|\n", text)


def strip_bullet(line: str) -> str:
    """Line without surrounding space and its Markdown bullet.

    Only one bullet goes, and a title framed by hyphens (*- Arcane Raise -*) keeps both.
    """
    line = line.strip()
    rest = _BULLET.sub("", line).strip()
    if line.startswith("- ") and rest.endswith(" -") and not rest.startswith("-"):
        return line
    return rest


def match_key(real_name: str) -> str:
    return squash(clean(real_name)).casefold()


def parse_text(text: str) -> list[Mapping]:
    out = []
    fenced = any(row.lstrip().startswith("```") for row in split_lines(text))
    inside = False
    for i, line in enumerate(split_lines(text), 1):
        if line.lstrip().startswith("```"):
            inside = not inside
            continue
        if (fenced and not inside) or ARROW not in line:
            continue
        line = strip_bullet(line)
        sort_name, real = line.split(ARROW, 1)
        if sort_name.strip() and real.strip():
            out.append(Mapping(sort_name.strip(), real.strip(), i))
    return out


def load(path: str | Path) -> list[Mapping]:
    return parse_text(Path(path).read_text(encoding="utf-8"))


def load_names(path: str | Path) -> list[str]:
    """Plain list of titles, one per line (Markdown bullets and links allowed)."""
    return names_from_text(Path(path).read_text(encoding="utf-8"))


def names_from_text(text: str) -> list[str]:
    """Titles from text: skips blank lines, ``# `` comments/headings, rules and fences,
    removes ``-``/``*`` bullets and a trailing ``: https://...`` store link."""
    names = []
    for line in split_lines(text):
        line = line.strip()
        if not line or line.startswith("```") or _COMMENT.match(line) or _RULE.match(line):
            continue
        line = strip_bullet(line)
        # "Title: https://store.steampowered.com/app/123" -> "Title"
        if ": http" in line:
            line = line.rsplit(": http", 1)[0]
        names.append(line.strip())
    return names
