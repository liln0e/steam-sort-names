"""Order a Steam wishlist with the same sort names as the library.

Steam has no sort name for wishlist entries, but the wishlist page lets you
type a position for each game. This module computes the target order (the
order the games would have in the library) and checks the real wishlist
against it through Steam's public ``IWishlistService/GetWishlist`` API.
"""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

from . import registry
from .order import display_key, sort_key
from .steam import _APP_TAG, store_ids

API = "https://api.steampowered.com/IWishlistService/GetWishlist/v1/?steamid={}"


@dataclass(frozen=True)
class Entry:
    app: str
    title: str
    sort_name: str | None  # None: Steam would show the official title

    @property
    def key(self) -> tuple:
        return sort_key(self.sort_name) if self.sort_name else display_key(self.title, True)


def entries(wishlist_text: str) -> list[tuple[str, str]]:
    """(app id, title) for every ``Title: https://store.steampowered.com/app/N`` line."""
    out = []
    for key_title, ids in _titles(wishlist_text):
        out.extend((i, key_title) for i in ids)
    return out


def _titles(text: str):
    for line in registry.split_lines(text):
        if "store.steampowered.com/app/" not in line:
            continue
        title = registry.strip_bullet(line).split(": http", 1)[0].strip()
        yield title, store_ids(line)[registry.match_key(title)]


def target_order(wishlist_text: str, mappings) -> list[Entry]:
    """Wishlist games in the order they should have, using the registry's sort names."""
    by_app, by_name = {}, {}
    for m in mappings:
        tag = _APP_TAG.match(m.real_name.strip())
        if tag:
            by_app[tag.group(2)] = m.sort_name
        else:
            by_name[registry.match_key(m.real_name)] = m.sort_name
    out = []
    for app, title in entries(wishlist_text):
        sa = by_app.get(app) or by_name.get(registry.match_key(title))
        out.append(Entry(app, title, sa))
    return sorted(out, key=lambda e: e.key)


def fetch(steamid: str, timeout: int = 30) -> dict[str, int]:
    """App id -> position, from the public API (the wishlist must be public)."""
    steamid = str(steamid).strip()
    if not steamid.isdigit():
        raise ValueError(f"not a SteamID64: {steamid!r} (17 digits, e.g. 7656119...)")
    req = urllib.request.Request(API.format(steamid), headers={"User-Agent": "steam-sort"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return positions(json.load(r))


def positions(api_response: dict) -> dict[str, int]:
    """App id -> priority. 0 means Steam has not ranked the game yet: it is shown last."""
    items = api_response.get("response", {}).get("items", [])
    return {str(i["appid"]): int(i.get("priority", 0)) for i in items}


@dataclass
class Check:
    misplaced: list   # (wanted position, entry, current position)
    missing: list     # entries not on the wishlist
    extra: list       # app ids on the wishlist but not in the list
    gaps: bool        # ranked positions are not exactly 1..n
    unranked: list    # entries with priority 0 (shown after every ranked game)

    @property
    def ok(self) -> bool:
        return not (self.misplaced or self.missing or self.extra)


def _shown_position(priority: int) -> tuple:
    # Priority 0 = not ranked yet: Steam shows those games after the ranked ones.
    return (priority == 0, priority)


def check(order: list[Entry], current: dict[str, int]) -> Check:
    present = [e for e in order if e.app in current]
    missing = [e for e in order if e.app not in current]
    listed = {e.app for e in order}
    extra = sorted(a for a in current if a not in listed)
    shown = sorted(present, key=lambda e: _shown_position(current[e.app]))
    where = {e.app: i for i, e in enumerate(shown, 1)}
    misplaced = [(i, e, where[e.app]) for i, e in enumerate(present, 1) if shown[i - 1] != e]
    ranked = sorted(p for p in current.values() if p)
    gaps = ranked != list(range(1, len(ranked) + 1))
    unranked = [e for e in present if current[e.app] == 0]
    return Check(misplaced, missing, extra, gaps, unranked)
