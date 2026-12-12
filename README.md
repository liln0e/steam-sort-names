# steam-sort-names

Keep every franchise in your Steam library together and in order, using
Steam's custom **sort names**.

Steam sorts alphabetically, so *Fallout: New Vegas* lands after *Fallout 4*,
*The Witcher* and *Witcher*-named games drift apart, and remakes, demos and
spin-offs end up anywhere. Steam lets you set a hidden sort name per game; this
project is a set of rules (and a small CLI) to choose those names consistently:

```
Resident Evil 00 -> Resident Evil 0
Resident Evil 01-1 -> Resident Evil (1996)
Resident Evil 01-2 -> Resident Evil
Resident Evil 07 -> Resident Evil 7 Biohazard
Resident Evil 08 -> Resident Evil Village
Resident Evil. Revelations 01 -> Resident Evil Revelations
Resident Evil.. Resistance -> RESIDENT EVIL RESISTANCE
```

It ships two things:

| | What | For |
|---|---|---|
| [`skill/steam-sort-names/`](skill/steam-sort-names/SKILL.md) | An agent skill (SKILL.md + full rules) | Claude or any LLM agent: the judgement calls (what is a pillar, an arc, a spin-off) |
| [`src/steam_sort/`](src/steam_sort/) | `steam-sort` CLI, Python 3.10+, no dependencies | The deterministic parts: Steam order, prefix normalization, code syntax, validation |

## The naming scheme in one minute

Steam orders `space < - < . < digits < letters`, case-insensitively. Codes are
built so that this order is the intended one:

| Code | Meaning | Example |
|---|---|---|
| `NN` | pillar (main entry), two digits | `BioShock 03` |
| `NN-1`, `NN-2` | versions / arc of a pillar (remaster, GOTY, direct sequels in one era) | `BioShock 01-2` |
| `NN-0` (`-0a`, `-0b`) | demo, beta, prologue of that pillar | `Survived By 01-0` |
| `NN.5` (`.3`, `.7`) | in-between game, not the main continuation | `Batman Arkham 02.5` |
| `NN-MM`, `NN-1+2` | one store entry holding several games | `Crash Bandicoot 01-03` |
| `Prefix. Series NN` | sub-series (one dot) | `Resident Evil. Revelations 01` |
| `Prefix.. Title` | spin-offs (one more dot per lower group) | `Resident Evil.. Resistance` |
| `Zx` / `Zy` / `Zz` | themed categories at the end (achievement art, software, adult) | `Zy Software. Wallpaper Engine` |

A saga is only renamed when Steam's own order of the official titles is wrong or
unreliable (decided by a symbol such as `:`). Otherwise the games keep their names.
A **registry** of approved names always wins, so names never change under you.

Full rules: [references/algorithm.md](skill/steam-sort-names/references/algorithm.md).

## CLI

```bash
pip install git+https://github.com/liln0e/steam-sort-names
steam-sort --help
```

```console
$ steam-sort compare "Fallout 4" "Fallout: New Vegas"
'Fallout 4'  <  'Fallout: New Vegas'
UNRELIABLE (decided by ':')

$ steam-sort prefix "F.E.A.R."
FEAR
$ steam-sort make "Half-Life" 01-2
Half Life 01-2
$ steam-sort make "Resident Evil" --level 2 --group Resistance
Resident Evil.. Resistance

$ steam-sort plan examples/fallout.txt        # step 3: keep official names?
Steam order:
  Fallout
  Fallout 4
  Fallout: New Vegas
UNRELIABLE  'Fallout 4' vs 'Fallout: New Vegas': decided by ':'
Steam order differs from the intended order.
Verdict: rename the whole saga

$ steam-sort check examples/proposal.txt --library examples/library.txt
7 mappings read
WARNING line 7: 'Metro 3' ends in a one-digit number; pillar codes use two digits (03)
ERROR   same saga written differently: Half Life, Half-Life
1 error(s), 1 warning(s)

$ steam-sort diff examples/registry.md examples/proposal.txt
ERROR   'Half-Life 2': proposal 'Half-Life 02' but registry fixes 'Half Life 02-1' (line 44)
1 error(s), 0 warning(s)
```

| Command | Does |
|---|---|
| `sort [file] [--official] [--mappings]` | sort names the way Steam does (`--official` skips leading *The*/*A*) |
| `compare A B` | which goes first, and whether that order is reliable |
| `prefix TITLE [--lang es]` | franchise title → prefix (`&` → and / y / et …) |
| `make PREFIX [CODE] [--level N --group T]` | build a sort name, validating the code |
| `parse NAME…` | explain the parts of a sort name |
| `plan [file] [--library L]` | can this saga keep its official names? (exit 0 = yes) |
| `check FILE [--library L]` | duplicates, prefix spelling, code clashes, sagas split in Steam's order |
| `diff REGISTRY PROPOSAL` | where a proposal disagrees with the fixed registry |

Mapping files are `sort name -> real name` lines. In Markdown files only lines
inside code blocks are read, so the registry can explain each decision in prose
(see [examples/registry.md](examples/registry.md)).

## Using the skill

* **Claude Code**: copy `skill/steam-sort-names/` into `~/.claude/skills/` (or a
  project's `.claude/skills/`).
* **Claude.ai**: upload the folder as a skill, or paste `SKILL.md` and
  `references/algorithm.md` into a Project's instructions.
* Give it your library list, optional wishlist and your registry. It answers with
  one code block of `sort name -> real name` lines plus unchanged / skipped counts
  and doubts.

To apply names in Steam, right-click a game → *Properties* → *Sort as*.

## How it was built

See [docs/case-study.md](docs/case-study.md): the rules were developed against a
real ~540-game library through eight full test runs until a run came back with
no doubts and no rule proposals.

## Development

```bash
pip install -e . pytest
pytest
```

MIT licensed.
