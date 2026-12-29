"""Parse and build sort names.

Shape of a sort name::

    <Prefix> <code>                       main line      Resident Evil 04-2
    <Prefix>. <code>                      main line behind its neighbours (every group one dot more)
    <Prefix>. <Series> <code>             sub-series     Resident Evil. Revelations 01
    <Prefix>.. <Spin-off title>           spin-off       Resident Evil.. Resistance
    <Prefix>... <Other group>             more groups    (one extra dot per level)

Codes (two-digit pillars, then optional parts)::

    05        pillar 5, only entry
    05-1      pillar 5, first version / arc entry (05-2, 05-3 ...)
    05-0      demo, beta or prologue of pillar 5 (05-0a, 05-0b for several)
    05.5      in-between game after pillar 5 (.3 and .7 when there are two)
    05.5-1    versions of an in-between game
    01-03     one store entry holding pillars 1 to 3
    10-1+2    one store entry holding two specific games of pillar 10

Because Steam orders ``space < - < . < digits < letters``, these codes sort
in the intended order: ``05 < 05-0 < 05-1 < 05.5 < 06`` and the main line
comes before ``Prefix. ...`` which comes before ``Prefix.. ...``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

CODE_RE = re.compile(
    r"(?P<pillar>\d{2})"
    r"(?:\.(?P<mid>\d))?"
    r"(?:-(?:(?P<range>\d{2})|(?P<sub>\d)(?P<letter>[a-z])?(?P<plus>(?:\+\d)+)?))?"
)
_TRAILING_CODE = re.compile(r"^(?P<head>.+?) (?P<code>\d{2}\S*)$")
_GROUP = re.compile(r"^(?P<prefix>[^.]+?)(?P<dots>\.+) (?P<rest>.+)$")


@dataclass(frozen=True)
class Code:
    pillar: int
    mid: int | None = None
    sub: int | None = None
    letter: str | None = None
    range_end: int | None = None
    plus: tuple[int, ...] = ()

    @classmethod
    def parse(cls, text: str) -> Code:
        m = CODE_RE.fullmatch(text)
        if not m:
            raise ValueError(f"not a valid code: {text!r}")
        plus = tuple(int(p) for p in m["plus"].split("+")[1:]) if m["plus"] else ()
        code = cls(
            pillar=int(m["pillar"]),
            mid=int(m["mid"]) if m["mid"] else None,
            sub=int(m["sub"]) if m["sub"] else None,
            letter=m["letter"],
            range_end=int(m["range"]) if m["range"] else None,
            plus=plus,
        )
        if code.range_end is not None and code.range_end <= code.pillar:
            raise ValueError(f"range must go up: {text!r}")
        if code.letter and code.sub != 0:
            raise ValueError(f"letters are only for -0 entries (-0a, -0b): {text!r}")
        return code

    def __str__(self) -> str:
        s = f"{self.pillar:02d}"
        if self.mid is not None:
            s += f".{self.mid}"
        if self.range_end is not None:
            s += f"-{self.range_end:02d}"
        elif self.sub is not None:
            s += f"-{self.sub}{self.letter or ''}" + "".join(f"+{p}" for p in self.plus)
        return s

    @property
    def slot(self) -> tuple:
        """Pillar slot this code occupies (used to detect clashes)."""
        return (self.pillar, self.mid)


@dataclass(frozen=True)
class SortName:
    raw: str
    prefix: str
    level: int  # dots: 0 = main line, 1 = first group after it, 2 = next ...
    group: str | None  # sub-series / spin-off title, None on the main line
    code: Code | None

    @property
    def saga(self) -> str:
        return self.prefix


def parse(name: str) -> SortName:
    name = name.strip()
    g = _GROUP.match(name)
    if g:
        rest = g["rest"]
        code = None
        try:
            return SortName(name, g["prefix"], len(g["dots"]), None, Code.parse(rest))
        except ValueError:
            pass
        t = _TRAILING_CODE.match(rest)
        if t:
            try:
                code = Code.parse(t["code"])
                rest = t["head"]
            except ValueError:
                code = None
        return SortName(name, g["prefix"], len(g["dots"]), rest, code)
    t = _TRAILING_CODE.match(name)
    if t:
        try:
            return SortName(name, t["head"], 0, None, Code.parse(t["code"]))
        except ValueError:
            pass
    return SortName(name, name, 0, None, None)


def build(prefix: str, code: str | None = None, *, level: int = 0, group: str | None = None) -> str:
    """Assemble a sort name from its parts (code is validated)."""
    parts = []
    if level:
        if not group:
            raise ValueError("a group level needs a group title")
        parts.append(prefix + "." * level)
        parts.append(group)
    else:
        parts.append(prefix)
    if code:
        parts.append(str(Code.parse(code)))
    return " ".join(parts)
