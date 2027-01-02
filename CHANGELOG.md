# Changelog

All notable changes to this project. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- README: the number of renamed games is now a round figure (more than 190).
- README: new colours for the banner, badges and pictures, and plain section headings.

## [0.8.1] - 2026-12-31

### Changed

- Updated the copyright notice. The licence is still MIT and the tool works the same.

## [0.8.0] - 2026-12-30

### Added

- The repository is also a Claude plugin marketplace: Claude Code and Claude.ai can install the skill as a plugin and get new versions by themselves. The install guide explains how to update every version and how to keep only one copy.
- The skill carries its version number and, if the AI can go online, says in one line when there is a newer one. It never updates by itself. This works in any AI, also with the ZIP and the prompt file.
- `steam-sort update-check`: compares the CLI and the installed skill folders with the latest version, without changing anything.
- The README and the rules say that the known list of achievement-art games is not complete, and how to add a missing one to your own registry.
- Themed categories: which fact decides each one and what to do when it is missing. The title never decides; adult games go by Steam's notice and then by the developer's mature-content note, achievement art by the icons themselves, and software by the type Steam gives the app.
- A series goes into a themed category whole when at least half of its games qualify, and a demo follows its game.
- Tools and soundtracks: how to tell them (Steam's `tool` and `music` types), where they go in their saga, when they keep their official name, and tools that belong to no game.

### Changed

- The skill folder moved from `skill/` to `skills/`, where Claude plugins look for it.
- Rules: the exceptions for in-between games and for dots after the prefix are named where the general rule is, an adult series that cannot be verified uses the single format, and the store's franchise field is explained only once.

## [0.7.0] - 2026-12-29

Found by running the tool on about 254,000 Steam titles: the public list of games plus older copies of it, which still have many retired games and demos, and then on names and types read from Steam itself.

### Added

- `check` says how to move an unrelated game that lands inside a saga: its own name without the space after the prefix (`Doom Cube` as `DoomCube`).
- Rules for cases they left open: neighbours that share a saga's first words, yearly editions, season and episode in one number (*Sam & Max 101*), years and figures that are not a position (*Anno 1800*, *Battlefield 1*), restarted counts (*Mortal Kombat 1*, *HITMAN*), reboots with the same title (*DOOM*), arcs with more than nine entries, titles in two languages, and a game listed twice.
- More rules: official decimals (*Crazy Machines 2.5*), lone or mixed years, digits that belong to the name (*Left 4 Dead*), three-digit numbers, one game in several apps, renamed franchises and daughter series.
- A saga with more neighbours than games can start its main line with a dot (`Room. 01`, `Room.. VR`): `parse` and `check` understand it, and `check` suggests it.
- Rules found by naming a simulated library of 230,869 entries: two sagas with the same name, numbers in words, seasons with two years, lone figures (*Fallout 76*), spin-offs with a demo, versions dated before their original, and what to do with a game without a number when nothing proves its place.
- `check` warns about a three-digit number in a saga (`Saga 100` sorts before `Saga 11`).
- Rules found by reading that library saga by saga: entries that hide from a search by title, the first game without a number, quantities and lone X or V that are not a position, demos that follow their game into sub-series and spin-offs, sub-series where only the second game has a number, and press and language builds.
- Rules found by checking the names against a real registry: AppIDs that are not an entry of their own, short prefixes shared by other sagas, first release instead of store date, numbers in words that are the title (*It Takes Two*), how far to trim a subtitle, and which facts have to be looked up because the titles do not tell them.
- Rules found by deciding by hand the 964 games without a number that hang from a numbered saga: how to tell a continuation, a version, a pack and a spin-off apart, official names that hide a game out of order (*Syberia - The World Before*), the store's franchise field, and two games that would end with the same sort name.
- Rules found by reading the remaining sagas and the games left outside one: search again for the saga's name after renaming it, same title is not the same saga, a longer title before the studio when two prefixes collide, full games called *Prelude* or *Trial*, prologues with a name of their own, and versions without a date.
- Rules found by reading every title left outside a saga, the 1,152 store franchises that were not together and the single games with a demo: sequels with a name of their own, numbers and words that belong to a single game's name, demos marked in other languages, side games by another studio, the original that goes before its special edition, demos whose title fits several games, and whole titles when an unrelated game starts the same.
- An adult series counts as a series even if only one of its games is in the lists.

### Changed

- `check` is linear in the size of the library.

### Fixed

- Lists: titles that start with `#` or `-` (`#KILLALLZOMBIES`, `-KLAUS-`) were dropped or cut. A comment or a bullet now needs a space after its sign.
- Lists: an invisible line separator (U+2028) inside a title no longer cuts it in two.
- `check` reports a repeated slot inside a sub-series (`Saga. Series 01` next to `Saga. Series 01-1`), not only on the main line.
- `check` no longer asks for two digits when the last one belongs to the title (`3 in 1`, `Dog Days of Summer v5 1`).
- `check` no longer takes `A Train` and `Train` for the same saga, and matches `Title (app N)` with the title in the library list.
- `plan` no longer keeps the official names of a saga with two apps that have the same title.
- `plan` no longer trusts an order decided by a trademark sign or a curly apostrophe (`Brand™ 2` next to `Brand Begins`).
- `prefix`: `A.I.M.2` gives `AIM 2` (it gave `AIM2`), two-letter acronyms without a last dot are joined (`E.Z` → `EZ`), `40,000` gives `40000`, and an accent used as an apostrophe (`Father´s`) counts as one.
- `prefix`: a written `(TM)` or `(R)` is dropped, words with combining marks (Thai, Hindi) are not split, and a title without letters or digits gives an error instead of an empty name (also in `make`).
- Titles match although one copy has invisible characters, odd spaces or double spaces.
- Lists: a title framed by hyphens (`- Arcane Raise -`) keeps the first one.

## [0.6.0] - 2026-12-23

### Added

- `plan --no-main-line` for a brand without a main line: it only checks that the games stay together, so a `:` between two of them no longer forces a rename.
- Rules for cases they left open: a brand that Steam already keeps together, a pack with extras, a lone demo, lettered titles in a numbered themed series, versions on sale that are not in the lists, library lists that are not in Steam's order, and names that depend on the account.

### Fixed

- `check` accepts a pack next to the games it contains (`Saga 01`, `Saga 01-03`, `Saga 02`). It reported the pack as a clash with the first game.

## [0.5.0] - 2026-12-17

### Changed

- New default order for the themed categories at the end of the library: `Zx Adult.`, `Zy Achievements.`, `Zz Software.` (before: `Zx Achievements.`, `Zy Software.`, `Zz Adult.`). The skill, the rules, the prompt, the examples and the README use it. A registry that already uses other prefixes still wins, so existing names don't change unless you rename them.

### Fixed

- `steam apply`, `steam verify` and `steam info` read Steam's app cache again. Since December 2026 the client keeps it in 256 files (`appcache/appinfo/appinfo_00.vdf` to `appinfo_ff.vdf`, format 42) instead of `appinfo.vdf`, so games newer than the library list, and software that only appears as a licence, were skipped. Both layouts are read, and a damaged file is skipped instead of hiding the whole cache.

## [0.4.0] - 2026-12-17

### Added

- [Use it for free, or by hand](docs/free-and-manual.md): the free ways to run the skill (Claude.ai Free, the Gemini app, ChatGPT Projects, Antigravity CLI, a local open-source setup with Ollama and OpenCode or Codex, any chat AI) and how to sort a saga by hand with the CLI.
- `steam-sort skill install --for antigravity` and `--for opencode` (both use the shared `.agents/skills` folder, which the default install already covers).
- `steam apply` and `steam verify` also find games in Steam's own cache (`appcache/appinfo.vdf` and `packageinfo.vdf`), so a game bought after the library list was made gets its name without editing the list. Only games that a known licence grants are used, and they are listed in the output.
- `steam info "<title or app id>"` shows what Steam's cache knows about a game: type, release date, licence, mature-content notices (such as *Adult Only Sexual Content*) and its current sort name.

### Changed

- The install guide and the README follow the tools as they are now: Antigravity replaced Gemini CLI, the Gemini app takes the skill ZIP (skills replaced Gems), and ChatGPT uses a Project on personal plans (Skills are for business plans and new Custom GPTs can't be created).
- The skill reuses the registry's prefixes for the themed categories when they differ from the defaults, and says how to handle games newer than the lists.

### Fixed

- `steam verify` and `steam where` no longer print `(version None)` when Steam has not written a namespace version yet.
- Piping the output into a command that stops reading early (such as `head`) no longer prints `error: [Errno 32] Broken pipe`.

## [0.3.2] - 2026-12-17

### Added

- A release workflow: pushing a `v*` tag builds the package, the skill ZIP and the prompt file and attaches them to the GitHub release, with the notes taken from this changelog.
- Package metadata for PyPI: keywords, classifiers and links to the docs, the changelog and the issues.

### Changed

- CI uses `actions/checkout@v6` and `actions/setup-python@v6`, tests Python 3.10 and 3.14, and runs with read-only permissions.
- Ruff also checks pyupgrade, comprehension, misc and pylint-error rules.

### Fixed

- A missing file, a bad code in `make` or an unreadable Steam file print one `error:` line and exit with 1 instead of a Python traceback.
- Printing titles such as *東方* or *™* on a console or redirected output with a narrow code page (common on Windows) no longer crashes; unprintable characters show as `?`.
- `plan` with an empty list (and `--library`) no longer crashes.
- `make --level` refuses negative levels.
- `wishlist check --steamid` refuses anything that is not a number before building the API address.
- Files read by the CLI are always closed.

## [0.3.1] - 2026-12-14

### Added

- On Windows the Steam folder is read from the registry (`HKCU\Software\Valve\Steam`), so Steam on another drive is found without `--steam-dir`.
- An animated demo of the CLI in the README, in place of the static screenshot.
- `ruff check` runs in CI next to the tests.
- This changelog.

### Changed

- The README links my Steam profile in "Why I made this".
- `steam apply --write` and `steam clear --write` replace Steam's files atomically (temporary file, then one rename), so a crash or a full disk never leaves them half written.
- Small code clean-ups found by ruff (files written with `with`, explicit `zip(strict=False)`, clearer names). No change in behaviour.
- The wishlist guide and the skill list the pitfalls seen when typing positions by hand: save by leaving the box, search matches parts of names, games at position 0, and never touching *Add to Cart*.

### Fixed

- `steam-sort wishlist check` treated games at position 0 (not ranked yet) as the first ones, so a right order was reported as wrong. Steam shows them last; `check` now does the same, lists them apart and leaves them out of the gaps note.

## [0.3.0] - 2026-12-12

### Added

- `steam-sort steam apply`: writes every sort name straight into Steam's own file (with Steam closed); Steam uploads them to the cloud when it starts. Dry run by default, backup before writing.
- `--clean` and `steam-sort steam clear`: remove all previous sort names, to start the library from zero.
- `steam-sort steam where / export / verify`: show the file, save the current names, check Steam has exactly your list.
- `steam-sort wishlist order / check`: the position to type for each wishlist game so it follows the same order, and a check against the real wishlist.
- Step-by-step guide: [docs/apply-in-steam.md](docs/apply-in-steam.md), including what is tested and what is not.

## [0.2.1] - 2026-12-12

### Added

- "Why I made this" in the README, and the Final Fantasy before/after image.

### Fixed

- The README link to the CLI section works again.
- `sort` and `plan` ignore `#` comments, bullets and store links in name lists, like `--library` already did.
- Install instructions no longer need git; updating with uv uses `--reinstall`.

## [0.2.0] - 2026-12-12

### Added

- `steam-sort skill install` puts the skill where Claude Code, Codex, Gemini CLI, GitHub Copilot and Cursor look for it, on Windows, macOS and Linux. Also `uninstall`, `where`, `zip` and `prompt`.
- Install guide for every AI and system: [docs/install.md](docs/install.md).
- Before/after images and a terminal screenshot in the README.
- Tests run on Windows, macOS and Linux.

### Changed

- The skill description fits Claude.ai's 200-character limit.
- The skill's `references` folder is packaged without setuptools warnings.

### Fixed

- Titles that end in a year (`USA 2020`, `Metro 2033`) are no longer reported as broken codes.

## 0.1.0 - 2026-12-12

First version (not published as a GitHub release).

### Added

- The naming rules: pillars, versions, in-between games, sub-series, spin-offs and themed categories at the end.
- The `steam-sort-names` agent skill with the full algorithm.
- The `steam-sort` CLI: `sort`, `compare`, `prefix`, `make`, `parse`, `check`, `diff` and `plan`, Python 3.10+ with no dependencies.
- A case study and example files.

[Unreleased]: https://github.com/liln0e/steam-sort-names/compare/v0.8.1...HEAD
[0.8.1]: https://github.com/liln0e/steam-sort-names/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/liln0e/steam-sort-names/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/liln0e/steam-sort-names/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/liln0e/steam-sort-names/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/liln0e/steam-sort-names/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/liln0e/steam-sort-names/compare/v0.3.2...v0.4.0
[0.3.2]: https://github.com/liln0e/steam-sort-names/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/liln0e/steam-sort-names/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/liln0e/steam-sort-names/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/liln0e/steam-sort-names/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/liln0e/steam-sort-names/releases/tag/v0.2.0
