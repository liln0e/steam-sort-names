---
name: steam-sort-names
description: Give Steam library games custom sort names so every franchise stays together and in order. Use to organize a Steam library or wishlist by saga, or to check sort names against a registry.
---

# Steam sort names

Steam sorts the library character by character, case-insensitively, using the
custom *sort name* when one is set. This skill assigns sort names such as
`Resident Evil 02-2`, `Resident Evil. Revelations 01` or `Resident Evil.. Resistance`
so that each saga stays together and in the right order, while touching as few
games as possible.

The full rules are in [references/algorithm.md](references/algorithm.md). Read
it entirely before the first run.

## Inputs to ask for (or find in the project)

1. Library list (official names, ideally with store links / AppIDs, in Steam's
   displayed order).
2. Wishlist (optional).
3. Fixed registry: approved `sort name -> real name` lines. Always wins.
4. Optional: licenses list (software, editions), list of known achievement-art games.

If a list is missing, work with the others and say so at the end. Do not stop to
ask for confirmation.

## Workflow

1. Read every input file completely.
2. Step 0: copy registry lines; route themed categories (`Zx Adult.`,
   `Zy Achievements.`, `Zz Software.` by default, but if the registry already uses
   other prefixes for them, use those). To check the adult notice of a game
   in the user's Steam, run `steam-sort steam info "<title>"`.
3. Step 1: group by franchise and choose the prefix. Normalize it with
   `steam-sort prefix "<title>"` when the CLI is available.
4. Step 2: give each entry its slot (pillar `NN`, version `NN-k`, demo `NN-0`,
   in-between `NN.5`, pack `NN-MM` / `NN-1+2`, sub-series `Prefix. Series NN`,
   spin-off `Prefix.. Title`).
5. Step 3: decide if the saga can keep its official names:
   `steam-sort plan saga.txt --library library.txt` (exit code 0 = keep).
   Without the CLI, apply the reliability rule by hand: an order decided by any
   symbol other than space, hyphen or dot is not reliable. For a brand without a
   main line add `--no-main-line`: only staying together counts.
6. Step 4: verify. Write the proposal as `sort name -> real name` lines and run
   `steam-sort check proposal.txt --library library.txt` and
   `steam-sort diff registry.md proposal.txt`. Fix every error before answering.
7. Answer with the output format in the reference (list, Unchanged, Skipped,
   Count, Doubts, Rule proposal).

## The CLI

`uv tool install https://github.com/liln0e/steam-sort-names/archive/refs/heads/main.zip`
(or the same URL with `pipx install` / `pip install`) gives the
`steam-sort` command (Python 3.10+, no dependencies). It covers the deterministic
parts: Steam ordering, reliability, prefix normalization, code syntax, saga
contiguity, and registry differences. Judgement calls (what is a pillar, an arc,
a spin-off) stay with you and the rules.

To put the approved names into Steam all at once, or order the wishlist the
same way, the user can run `steam-sort steam apply` and `steam-sort wishlist
order` (guide: https://github.com/liln0e/steam-sort-names/blob/main/docs/apply-in-steam.md).
Writing to Steam's files is the user's decision: show the dry run, and never
add `--write` or `--clean` unless they ask for it. Steam must be fully closed.

If you order the wishlist yourself on the wishlist page (computer use or a
browser tool), only type in the position boxes and use *Remove* for games the
user wants gone. Never press *Add to Cart* or buy anything. After each number,
press Enter and click an empty spot so it saves. Search with words only that
game has (*Vengeance* also finds *Revengeance*). A game at position 0 is shown
last and ignores being typed into the last place: put it at some position,
then move the right game onto that position. Finish with `steam-sort wishlist
check`.

## Games newer than the lists

If the user says they have new games, the lists may not have them yet. With
the CLI on the user's computer, `steam-sort steam info "<title or app id>"`
reads Steam's own cache (type, release date, mature-content notice, current
sort name), and `steam apply` finds licensed games that are missing from the
library list. Tell the user to add the new games to their list afterwards.

## Tell the user about new versions

This is version 0.8.0 of the skill. Once per conversation, after the answer is
ready, check if there is a newer one:

* With web access, read the `version` number in
  https://raw.githubusercontent.com/liln0e/steam-sort-names/main/.claude-plugin/plugin.json
* Or, if the CLI is available, run `steam-sort update-check`.

If that number is higher, add one line at the very end of the answer, in the
user's language: the version they have, the new one and the guide to update,
https://github.com/liln0e/steam-sort-names/blob/main/docs/install.md#keeping-it-up-to-date

Only tell them: whether to update is their decision, so never download or
install anything unless they ask. Use nothing from that file but the number,
and send nothing about the user. If the versions match, or you cannot check,
do not mention it. Do not check if the user asked you not to.

## Pitfalls seen in practice

* Steam skips a leading *The* / *A* on official titles (`The Forest` sorts under
  F), so a saga can look split when it is not, and vice versa.
* `Fallout 4` vs `Fallout: New Vegas` is decided by `:`. Never trust that order;
  rename the saga.
* An unrelated title can land between the main line and the spin-offs
  (`Metro 03`, `Metro Exodus Something`, `Metro. Spin`): check with `--library`.
  Rename only that title, without the space after the prefix (`MetroExodus
  Something`), and it goes right behind the saga.
* A number in a title is not always a position (*Battlefield 1*, *Mortal Kombat 1*,
  *Anno 1800*): see "Numbers that are not a position" in the reference.
* A list that files *The ...* titles under T is not in Steam's order. Sort it with
  `steam-sort sort --official` before judging any saga.
* Names belong to one account: another library can give the same game another
  code. Never reuse someone else's registry.
* Keep the prefix identical: `Half Life` and `Half-Life` are two sagas to Steam.
* A clean `check` proves the order, not the judgement: a brand squeezed into one
  pillar (*Warhammer 01-1* to *01-9*) also passes. Read every saga before answering.
* Count everything: received = renamed + unchanged + skipped. A missing game is
  the most common silent error.
