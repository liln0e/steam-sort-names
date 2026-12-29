"""Turn a franchise title into a sort-name prefix.

Rules:
* no leading article (The, A, An);
* no ™ ® © and no punctuation except the straight apostrophe;
* a symbol between words becomes a space (Half-Life -> Half Life,
  STEINS;GATE -> Steins Gate when title-cased by the caller);
* dots inside an acronym are removed (F.E.A.R. -> FEAR);
* the comma of a large number is removed (40,000 -> 40000);
* ``&`` is written as the conjunction of the title's language
  (and, y, et, und, e ...).
"""

from __future__ import annotations

import re
import unicodedata

from .order import clean, squash

AMPERSAND = {"en": "and", "es": "y", "fr": "et", "de": "und", "it": "e", "pt": "e"}

_ARTICLE = re.compile(r"^(the|a|an)\s+", re.IGNORECASE)
# Single letters joined by dots; the last dot is optional (F.E.A.R., W.M.D, E.Z).
_ACRONYM = re.compile(r"(?<![\w.])(?:(?:[^\W\d_]\.)+[^\W\d_](?![^\W_])\.?|(?:[^\W\d_]\.){2,})(?P<glued>(?=[^\W_]))?")
_WRITTEN_MARK = re.compile(r"\s*\((?:tm|r)\)(?!\w)", re.IGNORECASE)  # "(TM)", "(R)"
_THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")


def normalize_prefix(title: str, lang: str = "en", *, drop_article: bool = True) -> str:
    """``drop_article=False`` is for text that already is a prefix (*A Train*)."""
    s = squash(clean(_WRITTEN_MARK.sub(" ", title)))
    if drop_article:
        s = _ARTICLE.sub("", s, count=1)
    s = _THOUSANDS.sub("", s)
    s = _ACRONYM.sub(lambda m: m[0].replace(".", "") + (" " if m["glued"] is not None else ""), s)
    s = s.replace("&", f" {AMPERSAND.get(lang, 'and')} ")
    # Keep letters, digits and the straight apostrophe; everything else
    # between words becomes a single space.
    # Combining marks (Thai, Hindi ... vowels) are part of their word.
    s = "".join(c if c == "'" or c.isalnum() or unicodedata.category(c)[0] == "M" else " " for c in s)
    return re.sub(r"\s+", " ", s).strip()
