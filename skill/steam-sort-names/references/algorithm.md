# Steam sort-name algorithm (full rules)

Steam lets you give any library entry a custom *sort name*. Steam sorts
character by character and case-insensitively, so a sort name does not need to
look like the title: it only needs to put the game in the right place.

## Inputs

* **Library list**: every app the user owns or can play (official names, ideally
  with store links / AppIDs, in the order Steam shows them).
* **Wishlist** (optional): ignore DLC and games not yet on Steam.
* **Licenses** (optional): only to add software (Steam does not list it with
  games in some views) and to tell which edition or pack the user owns.
* **Fixed registry**: approved `sort name -> real name` lines. Copy them as they
  are. A fixed number reserves the earlier numbers of its saga.
* **Known categories** (optional): e.g. a list of "achievement art" games.

These files are the only source of truth for *what the user has*. An AppID
identifies the exact edition. Match names ignoring ™, ® and typographic
apostrophes.

## Commands

* `sort`: specific games, the library, the wishlist, or everything (no repeats).
* `audit`: one saga or everything; report only differences with the registry
  and with Steam's real order, with the fix.
* `map`: one saga; one line per PC entry: code · name · owned / wishlist / missing.

## Priorities (first rule wins when two clash)

1. Registry and themed categories: final, even if they contradict the rest. If
   something new seems to require revising them, apply the rule without touching
   them and report it under *Doubts*.
2. Correct order in Steam, with every saga together.
3. Stability: a new game does not force renaming games already owned. If its slot
   is taken, use the next free `-k`. Only rename the others if the newcomer breaks
   a saga that kept its official names, and say so.
4. Official numbering.
5. Real structure: pillars, arcs and eras.
6. First release date, on any platform.
7. Story chronology, which never decides on its own.

## PC universe

Count every game of the saga on Steam for PC, owned or not: on sale, announced
with a title, or delisted only if it is in the user's lists. What is not on
Steam or announced (consoles, mobile, other stores) takes no number and reserves
no `-1`, except for official numbering and the registry. Number the whole saga
and output only the user's games; never compact: missing entries leave their
numbers free. Anything unverified goes to *Doubts* as "unverified".

Because delisted games and saga membership depend on the lists, the same game can
get a different name in another account. Work out each account from its own lists
and registry; never copy names from one to another.

## Algorithm

**Step 0.** If the game is in the registry, copy its line and jump to step 4. If
it fits a themed category, name it there and jump to step 4. If it belongs to a
registry saga but is not listed, the saga's numbers and prefix are fixed: use
the next free slot.

**Step 1. Group by franchise (IP)**, not by a shared word. Same studio or style
is not a saga; an official sequel is, even without the brand name (*Platform 8*
after *The Exit 8*); a spiritual successor is not; a crossover goes with the
saga of its base title (*Viscera Cleanup Detail: Shadow Warrior* goes with
*Viscera Cleanup Detail*).

Prefix: the registry's, or else the most widespread name of the saga (if every
game of a brand belongs to one series, that series: *Batman Arkham*), with:

* no leading article (The, A, An);
* no ™ ® © and no symbols except the straight apostrophe; a symbol between
  words becomes a space (*Half-Life* → `Half Life`, *STEINS;GATE* →
  `Steins Gate`); dots of an acronym are dropped (*F.E.A.R.* → `FEAR`);
* `&` written as the conjunction of the title's language (and, y, et ...);
* the same spelling in every entry.

**Step 2. Position of each entry**, first test that applies:

1. standalone (only entry of the saga in the lists, even if it is a demo or a
   tool): official name;
2. one Steam entry with several games: pack / compilation;
3. version, expansion, bridge, demo or tool of another game: that game's slot;
4. pillar (shared if it forms an arc);
5. sub-series;
6. in-between `.5`;
7. spin-off.

**Step 3. Rename or not?** Sort the official names of the saga's games in the
user's lists as Steam would (Steam skips a leading *The* / *A* on official
names, with rare exceptions; use the real library order when available, but not
if the list files *The ...* titles under T: another tool sorted it, so use
`steam-sort sort --official`). That order is *reliable* if it is decided by
letters, digits, space, hyphen or dot, or if one name is a prefix of the other.
It is **not** reliable when the first differing character of either name is
another symbol (`: ! ™ ® &` or parentheses; *Fallout 4* vs *Fallout: New
Vegas*).

If it is reliable **and** matches step 2 (saga together, main line in order,
versions by release, demos before their game, tools after; sub-series and
spin-offs may be mixed, except a sub-series landing before an older pillar),
rename nothing. Otherwise rename the **whole** saga.

**Step 4. Verify** the final list as Steam would sort it: each saga together and
in order (`.5` in place, sub-series and spin-offs after), identical prefix, no
repeated name.

## Codes

Steam order: `space < - < . < digits < letters`. The codes are designed so this
order is the intended one.

**Pillar (`NN`, two digits).** Has the next official number, or the franchise
presents it as the main continuation of its line. No suffix if it is the only
entry of the pillar in the PC universe (not just in the lists) and there is no
`-0`: a remaster on sale that the user does not own still makes the original `-1`.

**Official numbering.** Roman and Arabic numerals become two digits (VII = 07);
an official suffix such as X-2 hangs from its pillar. A game without a number
never takes a number carried by another game (it becomes `.5`, `-k` or leaves
the main line); if it is the main continuation and nobody carries that number,
it takes it (*BioShock Infinite* = 03, *Assassin's Creed Unity* = 05). A numbered
volume with a subtitle takes its number by position. A `0` in the title is `00`
only for the prequel of a numbered series (*Resident Evil 0*); in a sequel
(*STEINS;GATE 0*) it goes by release.

**In-between (`NN.5`; `NN.5-k` with versions; `.3` and `.7` when there are
two).** Only if all five hold:

1. full game with its own app and price;
2. same line (genre and gameplay);
3. released between two pillars or after the last one;
4. not the main continuation: no own official number, usually another team,
   parallel story or side prequel;
5. does not fit better as version, arc, bridge, sub-series or spin-off.

Being a prequel, remake, VR or multiplayer does not make a game `.5` by itself.

**Arcs and versions (`NN-1` … `NN-9`, by release).** Several games share a pillar
only with direct continuity (same story, protagonist or world, no time jump) or
an era the franchise presents as such (trilogy, era), and only if they do not
carry different official numbers. Closeness in time does not count; when in
doubt, separate pillars. A trilogy the franchise presented as such with its
games (Tomb Raider's *Survivor* trilogy) is an arc; a later pack or remaster
that bundles games does not create one. A **version** (remake, remaster,
Enhanced / Special / Definitive Edition, port with substantial changes, VR of
the same game, GOTY or Complete with DLC) shares the pillar; a year in brackets
in the title is not part of the name. An expansion with its own app is `-k` of
its pillar, or `.5` if it is a full game that passes the test.

**Bridges and demos (`NN-0`; several: `-0a`, `-0b`; the main game becomes
`-1`).** Prologue or bridge: short game that introduces or links an entry.
Demo, beta or playtest of a specific game: `-0` even if it came out later and,
when other games of the saga are in the lists, even if that game is not (its
`-1` stays reserved). Also for a single game with its demo (`Survived By 01-0`
beta, `Survived By 01-1` game). A demo that is the only entry of its saga keeps
its official name.

**Sub-series (`Saga. Series NN`).** Own series with two or more games in the PC
universe and its own brand or numbering. Uses the series' official numbering,
or release order, and never enters the main numbering. Same rules inside.

**Spin-offs** (no number, alphabetical; after the dots, the title without the
saga name, trimming the subtitle when not needed: `Danganronpa. Another
Episode`). Everything else in the franchise: other genre or approach, derived
multiplayer, crossover, standalone VR or mobile. **Tools**: test servers, editors,
SDKs, dedicated servers and soundtracks with their own app.

**Dots after the prefix** only order the groups behind the main line, from more
to less important, with no limit (`.`, `..`, `...`). Usual order: sub-series,
spin-offs, other groups, tools. The first existing group gets one dot and each
following group one more; never leave empty levels. Without sub-series a
spin-off gets one dot (`Devil May Cry. DmC`); with sub-series these get one
(`Resident Evil. Revelations 01`) and spin-offs two (`Resident Evil.. Resistance`).

**Brand without a main line** (licences with very different genres or studios):
no pillars; brand prefix, series of two or more games as sub-series, the rest as
spin-offs. If the official names already keep the brand together, with each tool
after its game, rename nothing (`steam-sort plan --no-main-line`). A licence
whose games do not share the brand name in the title (Tolkien: LEGO,
Middle-earth, LOTRO) is not a brand: each game or series goes on its own.

**Packs and compilations.** A `/bundle/` or `/sub/` link is a pack, not an
entry: work with the apps it contains. A Steam entry with several games is
numbered as one entry: consecutive pillars with clean numbering, not counting
extras such as films or bonus episodes → `NN-MM` (`Crash Bandicoot 01-03`),
which can sit next to the same games owned separately (`01`, `01-03`, `02`,
`03`); two or three specific games that are not a range → joined codes (`Final
Fantasy 10-1+2`); a mix of games, spin-offs and films with no usable numbering →
one block per main-line entry, `01`, `02` … by release (model: Kingdom Hearts).

## Themed categories

Same priority as the registry; they go at the end of the library and the name has
no leading article. Default prefixes (rename them to taste, keep the `Z` + letter
trick so they sort last and in a fixed order; when the registry already uses
other prefixes for these categories, those win):

* `Zx Adult.` — games whose main purpose is explicit sexual content, or with
  Steam's *Adult Only Sexual Content* notice. Mature themes, occasional scenes or
  violence are not enough. An adult game always goes here, even if it belongs to
  a saga or is an achievement-art game (mention it under *Doubts*).
  `steam-sort steam info "<title>"` shows the notice when the game is in the
  user's Steam.
* `Zy Achievements.` — games whose achievement icons form letters, text or
  symbols for profile showcases. Being an "achievement hunter" game is not enough.
* `Zz Software.` — programs and utilities that are not games.

Format: `Zx Adult. Name` for a single game; `Zx Adult. Series NN` for a series
(two or more games on PC with the same base title; official episode number, or
release order). In a series with official numbers, a title with a letter or word
instead of a number keeps it (`Series 08`, `Series S`). A concrete hint that
cannot be verified goes to *Doubts* without moving the game; an odd title is not a hint.

## Output

No preamble. One code block, one line per renamed game (`sort name -> real
name`), in the order they will appear in Steam. The real name is the one in the
user's lists. Include registry games too (copied unchanged). If a new game forces
renaming others, also list them under **Also changes**.

Then: **Unchanged** (games keeping their official name), **Skipped** (ignored
items), **Count** (`received = renamed + unchanged + skipped`), and **Doubts**
(only if any: one line per case with the chosen option, the alternative and why it
was rejected). If a case is not covered or two rules clash, decide, flag it under
Doubts and close with **Rule proposal:** and a line ready to paste into the rules.
