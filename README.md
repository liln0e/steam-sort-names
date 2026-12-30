<p align="center">
  <img src="docs/img/banner.svg" alt="steam-sort-names: keep every saga in your Steam library together and in order" width="100%">
</p>

<p align="center">
  <a href="https://github.com/liln0e/steam-sort-names/actions/workflows/tests.yml"><img src="https://github.com/liln0e/steam-sort-names/actions/workflows/tests.yml/badge.svg" alt="Tests on Windows, macOS and Linux"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-c77dff" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-none-ff7ab6" alt="No dependencies">
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent%20Skills-open%20standard-9d4edd" alt="Agent Skills open standard"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-7a2a6e" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#-why-i-made-this">Why I made this</a> ·
  <a href="#-the-problem">The problem</a> ·
  <a href="#-the-naming-scheme">Naming scheme</a> ·
  <a href="#-install-in-your-ai">Install in your AI</a> ·
  <a href="#-the-cli">CLI</a> ·
  <a href="#-into-steam-in-one-go">Into Steam</a> ·
  <a href="docs/case-study.md">Case study</a>
</p>

Steam sorts your library alphabetically, which breaks most sagas: remakes jump
ahead of the originals, *Fallout: New Vegas* lands after *Fallout 4*, and games
that start with *The* end up hundreds of rows away from their series.

Steam lets you give every game a hidden **sort name** (*Properties → Sort as*).
**steam-sort-names** is a set of rules for choosing those names so that every
saga stays together and in order, while touching as few games as possible.
It comes as an **agent skill** that works in Claude, ChatGPT, Codex, Gemini,
Antigravity, Copilot, Cursor, OpenCode or any chat AI, plus a small **Python CLI** for the parts that
should not be left to guesswork.

## 💜 Why I made this

I wanted my Steam library to show my games in the order I'd actually play
them, and Steam kept getting it wrong.

Assassin's Creed was where it started: I wanted the series in release order,
with Ezio's three games together, and alphabetical order mixes them up.
Final Fantasy was worse. *LIGHTNING RETURNS* is the only one whose name doesn't
start with "Final Fantasy", so it ended up more than a hundred games away from
XIII and XIII-2. *Resident Evil 0* came after the first game, and the first
*Witcher* didn't even sit with the other two.

So I wrote my own sorting rules, to my taste:

* **Series go in release order**, almost always. Story order only decides
  when release order can't.
* **Everything else is plain alphabetical order**, just done properly
  (numbers with two digits, so 0 goes before 1 and 10 after 9).
* **Things that aren't regular games go to the end:** software and tools,
  adult games, and the games I only own because their achievements draw
  letters on my profile. Each one gets its own shelf, so they never get in the
  way.

The rules grow with my library. Every time a new game doesn't fit, I refine
them and write the decision down in the registry, so the next one is easy.

My own library is where all of this gets tested. If you want to say hi, I'm
[liln0e on Steam](https://steamcommunity.com/id/liln0e/) 🎮

## 🎮 The problem

These images are built from my own library (about 540 games): the same
sagas before and after applying the rules.

<p align="center">
  <img src="docs/img/before-after-resident-evil.png" alt="Resident Evil in Steam's default order versus with sort names" width="100%">
</p>

<p align="center">
  <img src="docs/img/before-after-final-fantasy.png" alt="Final Fantasy: Lightning Returns lands 108 games away by default, together with sort names" width="100%">
</p>

<p align="center">
  <img src="docs/img/before-after-life-is-strange.png" alt="Life is Strange split in two places by default, together with sort names" width="100%">
</p>

In total the rules renamed **191 games** across more than 30 sagas. The rest
kept their official names because Steam already sorted them correctly.

## 🧩 The naming scheme

<p align="center">
  <img src="docs/img/code-anatomy.png" alt="Anatomy of a sort name: prefix, pillar, in-between and version codes, and dots for sub-series and spin-offs" width="100%">
</p>

Steam compares names character by character, ignoring case, with
`space < - < . < digits < letters`. Every code is built so that this order is
exactly the one you want:

| Code | Meaning | Example |
|---|---|---|
| `NN` | pillar: a main entry, always two digits | `BioShock 03` |
| `NN-1`, `NN-2` | versions or an arc of one pillar (remaster, GOTY, direct sequels) | `BioShock 01-2` |
| `NN-0` (`-0a`, `-0b`) | demo, beta or prologue of that pillar | `Survived By 01-0` |
| `NN.5` (`.3`, `.7`) | in-between game, not the main continuation | `Batman Arkham 02.5` |
| `NN-MM`, `NN-1+2` | one store entry that holds several games | `Crash Bandicoot 01-03` |
| `Prefix. Series NN` | sub-series (one dot) | `Resident Evil. Revelations 01` |
| `Prefix.. Title` | spin-offs (one more dot per lower group) | `Resident Evil.. Resistance` |
| `Zx` / `Zy` / `Zz` | themed shelves at the end (adult, achievement art, software) | `Zz Software. Wallpaper Engine` |

Three ideas keep it stable:

* **Rename only when needed.** A saga is renamed only if Steam's order of the
  official titles is wrong or depends on a symbol such as `:`. Otherwise every
  game keeps its name.
* **New games never push old ones.** A newcomer takes the next free slot.
* **A registry wins.** Approved names go into a registry file that always
  overrides the rules, so names never change under you.

**Achievement-art games are not all known.** Steam has no tag for games whose
achievement icons draw letters or symbols. The usual source is a Steam curator,
[Letter Text & Symbol Achievement](https://store.steampowered.com/curator/31449585),
and its list is not complete, so the skill can miss some. In the last test, with
a simulated library of 230,869 entries, 586 went to this shelf: the icons of 223
were checked, 339 rely on the curator's description, and 24 are there for their
series, their demo or an earlier list. If you own one that it does not recognise, add a line to your own
registry and it will always go to that shelf:

```
Zy Achievements. Some Game -> Some Game
```

The complete rules, with priorities, the step-by-step algorithm and the test
for in-between games, are in
[`references/algorithm.md`](skills/steam-sort-names/references/algorithm.md).

## 🤖 Install in your AI

The skill follows the open [Agent Skills](https://agentskills.io) format, so
the same files work everywhere. With the CLI installed, one command sets it up
for Claude Code, Codex, Antigravity, OpenCode, Copilot and Cursor:

```bash
steam-sort skill install
```

| AI | Quick setup | Windows · macOS · Linux |
|---|---|---|
| <img src="https://img.shields.io/badge/Claude%20Code-d97757" alt=""> | [plugin that updates itself](docs/install.md#claude-code), or `steam-sort skill install --for claude` | ✅ ✅ ✅ |
| <img src="https://img.shields.io/badge/Claude.ai-d97757" alt=""> | [plugin that updates itself](docs/install.md#claudeai-and-the-claude-apps), or upload [`steam-sort-names.zip`](https://github.com/liln0e/steam-sort-names/releases/latest) in *Customize → Skills* | 🌐 any browser |
| <img src="https://img.shields.io/badge/ChatGPT-10a37f" alt=""> | the prompt file in a Project (any plan), or the ZIP in *Skills* (business plans) | 🌐 any browser |
| <img src="https://img.shields.io/badge/OpenAI%20Codex-10a37f" alt=""> | `steam-sort skill install --for codex` | ✅ ✅ ✅ |
| <img src="https://img.shields.io/badge/Antigravity-4285f4" alt=""> | `steam-sort skill install --for antigravity` (replaced Gemini CLI) | ✅ ✅ ✅ |
| <img src="https://img.shields.io/badge/Gemini%20app-4285f4" alt=""> | upload [`steam-sort-names.zip`](https://github.com/liln0e/steam-sort-names/releases/latest) in *Customize → Skills* | 🌐 any browser |
| <img src="https://img.shields.io/badge/GitHub%20Copilot-6e40c9" alt=""> | `steam-sort skill install --for copilot` | ✅ ✅ ✅ |
| <img src="https://img.shields.io/badge/Cursor-555555" alt=""> | `steam-sort skill install --for cursor` | ✅ ✅ ✅ |
| <img src="https://img.shields.io/badge/OpenCode-555555" alt=""> | `steam-sort skill install --for opencode` (open source, local models) | ✅ ✅ ✅ |
| <img src="https://img.shields.io/badge/any%20other%20AI-9d4edd" alt=""> | paste the prompt file into its instructions | 🌐 |

In Claude, install it as a plugin and new versions arrive by themselves. In
Claude Code:

```text
/plugin marketplace add liln0e/steam-sort-names
/plugin install steam-sort-names@liln0e
```

Then enable auto-update once in `/plugin` → **Marketplaces** → **liln0e**.
In the other AIs, the skill tells you when there is a new version, if the AI
can go online, and you decide whether to update:
[Keeping it up to date](docs/install.md#keeping-it-up-to-date).

**Step-by-step instructions for every AI and system:
[docs/install.md](docs/install.md).** No paid AI? There are free plans, a
fully local open-source setup and a by-hand method:
[Use it for free, or by hand](docs/free-and-manual.md). The CLI is tested on Windows, macOS and
Linux. The skill follows each tool's official docs, but I haven't tried it
inside every AI yet: [here's exactly what has been tested](docs/install.md#what-has-been-tested).

Then ask *"Sort my Steam library"* and give it your library list, your wishlist
(optional) and your registry. It answers with one block of
`sort name -> real name` lines plus the games it left alone, the skipped ones
and any doubts.

## 💻 The CLI

Install it once (it works the same on Windows, macOS and Linux; see the
[install guide](docs/install.md#step-1--install-the-cli-windows-macos-linux)
for uv and Python):

```bash
uv tool install https://github.com/liln0e/steam-sort-names/archive/refs/heads/main.zip
```

<p align="center">
  <img src="docs/img/cli-demo.gif" alt="steam-sort comparing two titles, planning the Fallout saga and doing a dry run of steam apply" width="100%">
</p>

The AI makes the judgement calls (what is a pillar, an arc, a spin-off). The
CLI handles everything that can be checked exactly, so agents that can run
commands use it to verify their answer:

| Command | What it does |
|---|---|
| `skill install / uninstall / where` | put the skill where your AI looks for it |
| `skill zip` · `skill prompt` | ZIP for Claude.ai or ChatGPT · one Markdown file for any chat AI |
| `update-check` | is there a newer version of the CLI or the skill? It only tells you |
| `sort [file] [--official] [--mappings]` | sort names the way Steam does (`--official` skips a leading *The* / *A*) |
| `compare A B` | which one goes first, and whether that order is reliable |
| `prefix TITLE [--lang es]` | franchise title to prefix (`Half-Life` → `Half Life`, `&` → and / y / et) |
| `make PREFIX [CODE] [--level N --group T]` | build a sort name and validate its code |
| `parse NAME…` | explain the parts of a sort name |
| `plan [file] [--library L] [--no-main-line]` | can this saga keep its official names? (exit code 0 = yes; `--no-main-line` for a brand whose games only need to stay together) |
| `check FILE [--library L]` | duplicates, prefix spelling, code clashes, sagas split by other games |
| `diff REGISTRY PROPOSAL` | where a proposal disagrees with the registry |
| `steam where / export / info / apply / clear / verify` | read and write the sort names in Steam's own files; `info` shows what Steam knows about a game ([guide](docs/apply-in-steam.md)) |
| `wishlist order / check` | the position for each wishlist game, and check the real wishlist |

<details>
<summary>More examples</summary>

```console
$ steam-sort prefix "F.E.A.R."
FEAR
$ steam-sort make "Half-Life" 01-2
Half Life 01-2
$ steam-sort make "Resident Evil" --level 2 --group Resistance
Resident Evil.. Resistance

$ steam-sort check examples/proposal.txt --library examples/library.txt
7 mappings read
WARNING line 7: 'Metro 3' ends in a one-digit number; pillar codes use two digits (03)
ERROR   same saga written differently: Half Life, Half-Life
1 error(s), 1 warning(s)

$ steam-sort diff examples/registry.md examples/proposal.txt
ERROR   'Half-Life 2': proposal 'Half-Life 02' but registry fixes 'Half Life 02-1' (line 44)
1 error(s), 0 warning(s)
```

Mapping files are `sort name -> real name` lines. In Markdown files only the
lines inside code blocks are read, so a registry can explain each decision in
prose (see [examples/registry.md](examples/registry.md)).
</details>

## 🚀 Into Steam in one go

Pasting about 190 names one by one in *Properties → Sort as* is slow, so the CLI
can write them all at once, straight into Steam's own file, and Steam uploads
them to the cloud the next time it starts. It makes the same edit I used to put
my own names into Steam (back then with two PowerShell scripts):

```bash
steam-sort steam export -o sort-names-before.txt         # your old names, just in case
steam-sort steam apply names.md --library library.md --clean           # dry run: shows every change
steam-sort steam apply names.md --library library.md --clean --write   # Steam closed; makes a backup first
steam-sort steam verify names.md --library library.md --clean          # after starting Steam
```

`--clean` removes every old sort name first, so the library starts from zero
with only yours. The wishlist has no sort names, but `steam-sort wishlist order`
gives the position to type in each game's box so it follows the same order,
and `wishlist check` confirms it.

**Step by step, with how Steam stores the names and how to undo it:
[docs/apply-in-steam.md](docs/apply-in-steam.md).**

## 📖 How it was built

The rules were developed against my real library through **eight full test
runs**, each in a clean session, until one came back with no doubts and no
rule proposals. Run 8 produced the same 191 renames as run 7. The whole
process, with what each run uncovered, is in the
[case study](docs/case-study.md).

## 🔧 Development

```bash
git clone https://github.com/liln0e/steam-sort-names
cd steam-sort-names
python -m pip install -e . pytest ruff
pytest
ruff check .
```

The tests run on Windows, macOS and Linux with Python 3.10 and 3.14 on every
push. Pushing a `v*` tag publishes a release with the skill ZIP and the prompt
file.

## License

[MIT](LICENSE) © Noelia Castro Rodríguez
