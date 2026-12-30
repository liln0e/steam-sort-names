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

An AppID is not always an entry of its own: some old AppIDs only lead to the store
page of a newer edition (*Batman: Arkham Asylum* opens the *Game of the Year
Edition*), and others are regional copies, pre-orders or placeholders nobody can
buy. Outside the lists they reserve nothing, and neither do demos or tools the
user does not have.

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

Do not stop at the titles: sequels and side games with a name of their own are the ones
most often missed (*Ion Fury* after *Bombshell*, *Lost Judgment* after *Judgment*, *Tangle
Tower* after *Detective Grimoire*, *Finding Paradise* after *To the Moon*). For each game
look at the franchise on its store page and at what its studio presents as the same story,
and check the two against each other.

Look for entries that hide from a search by title: no separator after the number
(*Command & Conquer 4 Tiberian Twilight*), a number stuck to the name
(*MotoGP13*, *Princess Maker2*), a sequel that changes the name (*Chaos on
Deponia*), and sequels by another studio (*Jagged Alliance*, *Ninja Gaiden 4*).

When a saga is renamed, search the lists once more for its name: no game of the
saga may keep its official name by oversight (*Octodad (Student Edition)*, *Call of
Juarez: The Cartel*). The other way round, the same title is not proof of a saga: two
games called *Eggplant* or *The Woods* by different studios keep their official names,
and so does *The Warriors: Street Brawl* next to *Warriors: Rise to Glory*.

Prefix: the registry's, or else the most widespread name of the saga (if every
game of a brand belongs to one series, that series: *Batman Arkham*), with:

* no leading article (The, A, An);
* no ™ ® © and no symbols except the straight apostrophe; a symbol between
  words becomes a space (*Half-Life* → `Half Life`, *STEINS;GATE* →
  `Steins Gate`); dots of an acronym are dropped (*F.E.A.R.* → `FEAR`) and so is
  the comma of a large number (*Warhammer 40,000* → `Warhammer 40000`);
* one language: a title written twice (*STRIDER / ストライダー飛竜*) gives only the
  part used by the rest of the saga;
* `&` written as the conjunction of the title's language (and, y, et ...);
* the same spelling in every entry;
* the longer common part when the first words alone are too short or shared with
  other sagas: *AI: THE SOMNIUM FILES* and its sequel → `AI The Somnium Files`, not
  `AI`; but *It Works: Electronics Repair Simulator* → `It Works`;
* the whole name of a single game with its demo: keep the figure, the lone letter or the
  word *Legacy* that belongs to it (*Hotel 188* → `Hotel 188 01-0`, *Evades X* → `Evades X`,
  *Hunter's Legacy* → `Hunter's Legacy`), and drop only the subtitle or the edition. If an
  unrelated game has the same first words, keep the subtitle too (*Metal: Hellsinger* →
  `Metal Hellsinger 01-1`, because of *METAL*).

A title that names its saga at the end belongs to it (*No Sleep For Kaname Date -
From AI: THE SOMNIUM FILES* → `AI The Somnium Files. No Sleep For Kaname Date`).

**Step 2. Position of each entry**, first test that applies:

1. standalone (only entry of the saga in the lists, even if it is a demo or a
   tool): official name;
2. one Steam entry with several games: pack / compilation;
3. version, expansion, bridge or demo of another game: that game's slot (a tool or
   soundtrack goes to the last group of the saga: see *Tools*);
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
another symbol (`: ! ™ ® &`, parentheses or a curly apostrophe; *Fallout 4* vs *Fallout:
New Vegas*). Look at the titles as they are written: a brand that carries `™` in one game
and not in the next is decided by that sign.

If it is reliable **and** matches step 2 (saga together, main line in order,
versions by release, demos before their game, tools after; sub-series and
spin-offs may be mixed, except a sub-series landing before an older pillar),
rename nothing. Otherwise rename the **whole** saga.

Test the games without a number and the versions too, because a tidy series of
numbers hides them: *Syberia - The World Before* sorts before *Syberia 2*, *METAL SLUG X*
(a version of the 2) after *METAL SLUG 3*, *GOD EATER RESURRECTION* (a remake of the first)
after *GOD EATER 3*, and *Vagrant Hearts Zero* after *Vagrant Hearts 2*. A sequel with its
number in the middle or at the start of the title (*3D Don't Die Mr Robot*, *Roots in the
Sky - The Hand of Glory 2*) also sorts away from the first game. And look inside each
sub-series, even when the main line is in order.

Two apps with exactly the same title have no order of their own: if they belong to
a saga, rename it.

**Step 4. Verify** the final list as Steam would sort it: each saga together and
in order (`.5` in place, sub-series and spin-offs after), identical prefix, no
repeated name.

**Neighbours with the same first words.** Steam puts `Doom Something` between
`Doom 06` and `Doom. VFR`, because space sorts before the dot. If a game in the
user's lists that is *not* part of the saga lands inside it (*Doom & Destiny*,
*Station 117*), rename only that game, with its own name and no space after the
saga's prefix: `Doomand Destiny`, `Station117`. It then goes right behind the saga.
If the neighbour is a saga, do the same with its prefix. This is allowed although
the game is already owned: keeping the saga together (priority 2) wins over
stability (priority 3). Never rename for a neighbour that is not in the lists.

When the neighbours are more than the games of the saga (*Room*, *Index*) and the
saga is not in the registry, move the saga instead: its main line takes one dot and
every group one more (`Room. 01`, `Room.. VR`). All of it goes behind the
neighbours and no other game changes.

**Two unrelated sagas with the same name.** The one in the registry, or else the one
with more games, keeps the prefix; the other adds its studio (`Room Fireproof 01`).
If all the games of the second one share a longer part of the title, use that before the
studio (`Raptor Call of the Shadows 01-1`, next to another *Raptor*; `Backrooms The Mall
01-1`), and never let two games end with the same sort name.

**The franchise field of the store** is written by the developer. It joins games that do
not share a title (*Chaos on Deponia*), but it is not proof: a generic word or a tool
(*Cats*, *Happy*, *Visual Novel*, *RPG Maker*) is not a saga. Ask for the same studio,
publisher or licence too. In a saga where most titles carry the brand,
a game that does not carry it is a spin-off, not the next pillar (*CAYNE* in
`STASIS.. CAYNE`), unless the franchise presents it as the continuation (*Supraworld* =
`Supraland 03`).

## Codes

Steam order: `space < - < . < digits < letters`. The codes are designed so this
order is the intended one.

**Pillar (`NN`, two digits).** Has the next official number, or the franchise
presents it as the main continuation of its line. No suffix if it is the only
entry of the pillar in the PC universe (not just in the lists) and there is no
`-0`: a remaster on sale that the user does not own still makes the original `-1`, and an
original still on sale goes before the special edition the user owns (*Skyrim Special
Edition* = `05-2`).

**Official numbering.** Roman and Arabic numerals become two digits (VII = 07);
an official suffix such as X-2 hangs from its pillar. A game without a number
never takes a number carried by another game (it becomes `.5`, `-k` or leaves
the main line); if it is the main continuation and nobody carries that number,
it takes it (*BioShock Infinite* = 03, *Assassin's Creed Unity* = 05). When nobody
carries the 1, the game without a number that came out before the 2 is 01
(*Freddi Fish and the Case of the Missing Kelp Seeds*); the same goes for the
first game of a sub-series. A numbered
volume with a subtitle takes its number by position. A `0` in the title is `00`
only for the prequel of a numbered series (*Resident Evil 0*); in a sequel
(*STEINS;GATE 0*) it goes by release.

**Numbers that are not a position.**

* *Yearly editions* use the last two digits of the year (*Farming Simulator
  2011* = 11, *NBA 2K26* = 26), as long as that keeps the release order (a series
  that crosses 1999/2000 goes by release). It takes two or more entries with a
  year: a lone year is not a number, and if years and numbers are mixed and break
  the release order (*Emergency 4*, *2012*, *5*, *2016*, *20*), the line goes by release.
* *Official decimals* are used as they are: *Crazy Machines 2.5* = `02.5`, and
  `.0` is dropped (*Disney Infinity 3.0* = 03).
* *A digit that is part of the name* is not a number (*Left 4 Dead*, *7 Days to Die*,
  *Worms 3D*): *Left 4 Dead 2* = `Left 4 Dead 02`.
* *Seasons* written with two years use the second (*Premier Manager 05/06* = 06).
* *Numbers in words or Unicode numerals* count as numbers (*Ys SEVEN* = 07,
  *Granny: Chapter Two* = 02, *Seek Girl Ⅳ* = 04), but only if another entry of the
  saga is there: *It Takes Two* and *Sector Six* are whole titles.
* *A lone figure far from the rest* is not a position (*Fallout 76*, *DOOM 64*): spin-off.
  When the game has no saga, the figure is part of its name (*Area 86* and its demo =
  `Area 86 01-1`, `Area 86 01-0`).
* *Quantities, units and times* are not a position (*Treasures of Seven*, *3 in 1*,
  *4 SCREENS, 1 PUTT*, *3:17 PM*, *18+*). Neither is a lone X or V, unless its
  neighbours are there (*Mortal Kombat X* = 10, next to 11).
* *Three digits* are never a pillar (`Saga 100` sorts before `Saga 11`): go by release.
* *Season and episode in one number* are the pillar and its `-k` (*Sam & Max 101* =
  `01-1`, *305* = `03-5`).
* *A year or figure of the setting* is not a number: go by release (*Anno 1602* =
  01 ... *Anno 1800* = 07; *Metro 2033* = 01).
* *A restarted count* does not reuse numbers: the new games follow the last
  pillar by release (*Mortal Kombat 1* from 2023 = 12, after 11; *HITMAN* from
  2016 = 06 and *HITMAN 2* = 07, because 02 is *Silent Assassin*; *Modern Warfare*
  from 2019 = `Modern Warfare 04`).
* If a game like these falls between two official numbers with none free, it is
  `.5` (`.3` and `.7` when there are two), even if it is a main entry
  (*Battlefield 1* goes between 04 and 05).

**Reboot with the same title.** It is not a version of the old game: it takes its
own pillar by release (*DOOM* from 2016 = 04, *DOOM* from 1993 = 01).

**The same game in several apps** (sold twice, one app per region or language,
separate single-player and multiplayer apps) is one pillar with `-k`: by release,
the main or single-player app first when they came out together, then the lower
AppID. A version never goes before its original, whatever its store date says.
Review, press, ratings, test and developer builds are tools. A language in
brackets (*(RU)*, *Korean*) is a version, and its demo a demo. A version without a
date goes next to the one it copies, not in front of all of them.

**Store dates.** The date on the store page is often the day a classic was added to
Steam, not its release. For the order of versions and arcs use the first release on
any platform: *Resident Evil 2 (1998)* goes before the 2019 remake, and *Crisis
Core* (2007) between *FINAL FANTASY VII* and its *REMAKE*. A year in brackets in the
title is that date. If there is no date, compare AppIDs.

**Renamed franchise and daughter series.** When a line changes its name but goes on
(*FIFA 23* → *EA SPORTS FC 24*, *Yakuza* → *Like a Dragon*), it is one saga, with
the name most entries carry and one numbering. A series born from another whose
titles do not carry the parent's name (*Persona* and *Shin Megami Tensei*) is a
saga of its own. A creator's or licence's name (*Tom Clancy's*, *Sid Meier's*,
*Marvel's*) does not make a saga, but it stays in the prefix if the titles carry it.

**In-between (`NN.5`; `NN.5-k` with versions; `.3` and `.7` when there are
two).** Only if all five hold (except the case at the end of *Numbers that are not a
position*):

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
the same game, DX, GOTY or Complete with DLC) shares the pillar; a year in brackets
in the title is not part of the name. An expansion with its own app is `-k` of
its pillar, or `.5` if it is a full game that passes the test. `-9` is the last
one: an arc with more entries becomes a sub-series (`-10` would read as a pack).

**Bridges and demos (`NN-0`; several: `-0a`, `-0b`; the main game becomes
`-1`).** Prologue or bridge: short game that introduces or links an entry.
Demo, beta, prototype or playtest of a specific game (also *体験版*, *试玩版*, *序章*,
*체험판*, or *Prologue* and *Demo* in the middle of the title): `-0` even if it came out later and,
when other games of the saga are in the lists, even if that game is not (its
`-1` stays reserved). Also for a single game with its demo (`Survived By 01-0`
beta, `Survived By 01-1` game). When the title of a demo fits several games of the saga,
its date or AppID says which one it belongs to: *Hitman™ Beta* is from 2016 → `06-0`, not
`01-0`. A demo that is the only entry of its saga keeps
its official name.

A demo always goes where its game goes: in the main line, a sub-series or a
spin-off, and also when its store page spells the studio in another way. Having a
demo does not turn a pillar into a sub-series. *Trial* in a name is not always a
demo (*Crown's Trial*), and *Prelude* can be a full game (*X3: Albion Prelude*, *ORION:
Prelude*): look at the price and the length. The free prologue often has a name of its
own (*First Steps*, *Teaser*, *Friend's Pass*, *Character Creator*), and one called only
*Saga: Prologue* belongs to the game with a subtitle that it introduces (*My Museum
Prologue: Treasure Hunter* is the `-0` of *My Museum: Treasure Hunter*). With the official names a demo sorts after its game, so
a saga with both is always renamed.

**Sub-series (`Saga. Series NN`).** Own series with two or more games in the PC
universe and its own brand or numbering. Uses the series' official numbering,
or release order, and never enters the main numbering. Same rules inside. When
only the second game carries a number (*Nash Racing: Pursuit*, *Nash Racing
Pursuit 2*), both are the sub-series and the first one is 01.

**Spin-offs** (no number, alphabetical; after the dots, the title without the
saga name, trimming the subtitle when not needed: `Danganronpa. Another
Episode`). Do not trim down to a word that only names a format (*VR*, *HD*, *Mod*):
*The Room VR: A Dark Matter* keeps `VR A Dark Matter`. In themed categories keep the
subtitle if other games on Steam share the title. Everything else in the franchise: other genre or approach, derived
multiplayer, crossover, standalone VR or mobile.

**Tools**: test servers, editors, SDKs, dedicated servers and soundtracks with their
own app. They are the last group of their saga, one dot more than the one before it,
and keep the title of the game they belong to: `Index.. 2 Soundtrack`, `Index.. 2
Dedicated Server`, `Index.. Editor`.

* Steam's type tells them (`tool` or `music` in `steam-sort steam info`), not the title:
  *Bonus Content*, *Official Score* and an audiobook can be `music`. The type is a hint
  for tools: an episode merged into another game may also show as `tool`.
* If the saga keeps its official names and the soundtrack or tool already falls behind
  its game (*Title*, *Title 2*, *Title Soundtrack*), rename nothing. If a game from
  outside the saga sits between them, only the tool is renamed: `Title. Soundtrack`.
* If no other entry of its saga is in the lists, it keeps its official name.
* A soundtrack of an adult or achievement-art game goes to that category, behind its game.
* Tools of no game (Proton, Steam Linux Runtime, Steamworks Common Redistributables,
  headset drivers) are `Zz Software.`.
* Both accept a custom sort name like any game (*Properties > Customization*): seen in
  the code of the Steam client, not tried yet. They only show in the library when its
  type filter includes them.

A sub-series or spin-off with a demo or another version uses codes like any other
game: `Index. Purger 01-0` (demo), `Index. Purger 01-1`.

**No number and no proof.** In a numbered saga, a full game without a number is a
pillar or `.5` only if something shows it (the franchise presents it so, or it
continues the story of the main line). Otherwise it is a spin-off, and so is a side game
by another studio. That settles the
case: it needs no *Doubts* line.

**Facts the title does not tell.** Which games form an arc or an era, which game
without a number is the main continuation, which one is a side story (`.5`) and which
sequel changed its name cannot be read from the titles. Look them up for every saga
with two or more games in the lists, decide once and write the result in the registry;
do not let the launch order or the wording decide them. In one real registry,
about half of the lines depended on facts like these.

What to look for in a game with a subtitle instead of a number:

* same studio, same genre, released after the last number, and it goes on with the line:
  the next number (*Disciples: Liberation* = 04, *Mafia: The Old Country* = 04);
* a numbered entry of the same series fills the gap: *Clutter Infinity*, between VI and IX,
  is the 07;
* a demo or an old edition of the same game with its number (*Hidden Clues 3: Gang Wars*
  for *Hidden Clues: Gang Wars*);
* the first game in an edition with another subtitle (*Earthlock: Festival of Magic*):
  a version of the first;
* a collection of the first games (*Dadish Collection*): `01-03`;
* another genre, a mobile or VR side game, a party or kart game: spin-off, as before.

**Dots after the prefix** only order the groups behind the main line (except in a saga
moved behind its neighbours, see step 4), from more to less important, with no limit (`.`, `..`, `...`). Usual order: sub-series,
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
* `Zy Achievements.` — games whose achievement icons form letters, text or
  symbols for profile showcases. Being an "achievement hunter" game is not enough.
  Steam has no tag for them and no list is complete, so also use the registry and the
  user's list of known games. The user adds a missing game with one registry line
  (`Zy Achievements. Some Game -> Some Game`).
* `Zz Software.` — programs and utilities that are not games.

**What decides each category.** The title never does: *Hentai no Hero* or *Strip
Miner* are not adult, and *Achievement Hunter* has no letters.

| Category | Fact to look at | When it is missing |
|---|---|---|
| `Zx` | The *Adult Only Sexual Content* notice (descriptor 3; `steam-sort steam info "<title>"` shows it as `adult`; the store page can be ahead of Steam's local copy). | The developer's mature-content note on the store page: in if it describes explicit sex, or nudity as the main content; out if it only speaks of revealing outfits, suggestive themes or an occasional scene. *Frequent Nudity or Sexual Content* (descriptor 4) alone is not enough. A game without a page or a note goes to *Doubts*. |
| `Zy` | The icons themselves (`https://steamcommunity.com/stats/<app>/achievements`). In: an alphabet, or a whole set of symbols (digits or 1 to 100, flags, emoticons, zodiac signs). Out: a loose word or a few letters, level numbers (`LVL 1` … `LVL 12`), drawings, one repeated icon. | The Steam curator *Letter Text & Symbol Achievement* describes the icons of several hundred games. A game missing from it can still belong here, and it also lists games with a word or two: read its description, being listed is not enough. Match by AppID: other studios reuse the same title (*ReX* and *REX*). Neither source says anything: *Doubts*. |
| `Zz` | The type Steam gives the app (`application` in `steam info`; the library's *Software* filter). | Some utilities are filed as games: emulators, virtual tabletops, editors, launchers and players without play of their own go in too. Desktop pets, idlers, trainers and typing games stay games, and an `application` that is plainly a game stays out. |

A series goes in whole when at least half of its games qualify; otherwise all of
it stays with its saga, except the adult games, which always go to `Zx`. A demo
follows its game. A commercial saga does not move to `Zy` because one entry has an
alphabet among its achievements.

Format: `Zx Adult. Name` for a single game; `Zx Adult. Series NN` for a series
(two or more games on PC with the same base title, even if only one is in the
lists; official episode number, or release order; if the series cannot be verified, use
the single format). In a series with official numbers, a title with a letter or word
instead of a number keeps it (`Series 08`, `Series S`). A concrete hint that
cannot be verified goes to *Doubts* without moving the game; an odd title is not a hint.

## Output

No preamble. One code block, one line per renamed game (`sort name -> real
name`), in the order they will appear in Steam. The real name is the one in the
user's lists. Include registry games too (copied unchanged). If a new game forces
renaming others, also list them under **Also changes**.

Then: **Unchanged** (games keeping their official name), **Skipped** (ignored
items, and a game listed twice under two spellings: it counts once), **Count** (`received = renamed + unchanged + skipped`), and **Doubts**
(only if any: one line per case with the chosen option, the alternative and why it
was rejected). If a case is not covered or two rules clash, decide, flag it under
Doubts and close with **Rule proposal:** and a line ready to paste into the rules.
A notice about a new version of the skill, if there is one, is the last line of all.
