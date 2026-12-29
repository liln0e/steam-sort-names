"""Steam library sort order.

Steam sorts library entries character by character, case-insensitively.
For the characters that matter for sort names the observed order is:

    space < hyphen < dot < digits < letters

Comparisons decided by any other symbol (``: ! ; & ( ) ™ ®`` ...) are not
reliable enough to build on, so :func:`compare` reports them as *unreliable*
instead of guessing.

When Steam shows the *official* title (no custom sort name), it also skips a
leading ``The`` or ``A`` (``The Forest`` sorts under F, ``A Way Out`` under W).
There are exceptions in the wild, so :func:`display_key` makes that optional.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

SAFE_CHARS = set(" -.0123456789abcdefghijklmnopqrstuvwxyz")
_TRADEMARKS = re.compile("[™®©]")  # ™ ® ©
_CURLY_APOS = re.compile("[‘’ʼ´`]")  # also the accents often typed instead of an apostrophe
_LEADING_ARTICLE = re.compile(r"^(the|a)\s+", re.IGNORECASE)


def clean(name: str) -> str:
    """Drop trademark signs and straighten typographic apostrophes."""
    name = _TRADEMARKS.sub("", name)
    name = _CURLY_APOS.sub("'", name)
    return unicodedata.normalize("NFC", name).strip()


def squash(name: str) -> str:
    """Drop invisible characters and make every run of spaces a single plain space.

    For matching and building names only: how Steam sorts these characters is
    not known, so :func:`compare` keeps seeing them (and calls them unreliable).
    """
    name = "".join(c for c in name if unicodedata.category(c) != "Cf")
    return " ".join(name.split())


def _rank(ch: str) -> tuple[int, int]:
    if ch == " ":
        return (0, 0)
    if ch == "-":
        return (1, 0)
    if ch == ".":
        return (2, 0)
    if ch.isdigit():
        return (3, ord(ch))
    if "a" <= ch <= "z":
        return (4, ord(ch))
    # Any other symbol: keep a stable position (by code point) between
    # space and hyphen, but callers should treat these as unreliable.
    return (0, 1 + ord(ch))


def sort_key(name: str) -> tuple:
    """Key that orders custom sort names the way Steam does."""
    return tuple(_rank(c) for c in clean(name).casefold())


def strip_article(name: str) -> str:
    """Remove a leading ``The`` / ``A`` the way Steam does for official titles."""
    return _LEADING_ARTICLE.sub("", clean(name), count=1)


def display_key(name: str, ignore_articles: bool = True) -> tuple:
    """Key for an official title as Steam shows it (no custom sort name)."""
    return sort_key(strip_article(name) if ignore_articles else name)


@dataclass(frozen=True)
class Comparison:
    order: int  # -1, 0, 1
    reliable: bool
    position: int | None  # index of the first differing character
    reason: str = ""


def compare(a: str, b: str) -> Comparison:
    """Compare two names as Steam would and say whether the result is safe.

    The result is reliable when the first differing character in both names is
    a letter, digit, space, hyphen or dot, or when one name is a prefix of the
    other.
    """
    x, y = clean(a).casefold(), clean(b).casefold()
    for i, (cx, cy) in enumerate(zip(x, y, strict=False)):
        if cx == cy:
            continue
        order = -1 if _rank(cx) < _rank(cy) else 1
        bad = [c for c in (cx, cy) if c not in SAFE_CHARS]
        if bad:
            return Comparison(order, False, i, f"decided by {bad[0]!r}")
        return Comparison(order, True, i)
    if len(x) == len(y):
        return Comparison(0, True, None)
    return Comparison(-1 if len(x) < len(y) else 1, True, min(len(x), len(y)))


def steam_sorted(names, ignore_articles: bool = False) -> list[str]:
    key = (lambda n: display_key(n, ignore_articles)) if ignore_articles else sort_key
    return sorted(names, key=key)
