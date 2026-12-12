"""Turn a franchise title into a sort-name prefix.

Rules:
* no leading article (The, A, An);
* no ™ ® © and no punctuation except the straight apostrophe;
* a symbol between words becomes a space (Half-Life -> Half Life,
  STEINS;GATE -> Steins Gate when title-cased by the caller);
* dots inside an acronym are removed (F.E.A.R. -> FEAR);
* ``&`` is written as the conjunction of the title's language
  (and, y, et, und, e ...).
"""

from __future__ import annotations

import re

from .order import clean

AMPERSAND = {"en": "and", "es": "y", "fr": "et", "de": "und", "it": "e", "pt": "e"}

_ARTICLE = re.compile(r"^(the|a|an)\s+", re.IGNORECASE)
_ACRONYM = re.compile(r"\b(?:[A-Za-z]\.){2,}")


def normalize_prefix(title: str, lang: str = "en") -> str:
    s = clean(title)
    s = _ARTICLE.sub("", s, count=1)
    s = _ACRONYM.sub(lambda m: m.group(0).replace(".", ""), s)
    s = s.replace("&", f" {AMPERSAND.get(lang, 'and')} ")
    # Keep letters, digits and the straight apostrophe; everything else
    # between words becomes a single space.
    s = re.sub(r"[^\w']+", " ", s, flags=re.UNICODE)
    s = s.replace("_", " ")
    return re.sub(r"\s+", " ", s).strip()
