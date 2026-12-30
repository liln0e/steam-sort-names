# Use it for free, or by hand

You don't need a paid AI to use steam-sort-names. This page lists the free
ways to run the skill, from free chat apps to a fully local, open-source setup,
and, if you'd rather not use AI at all, how to do it by hand with the free CLI.

Everything here costs nothing. Free plans change often, so check the linked
page if something looks different. Last checked: December 2026.

| Option | Cost | What you need | Best for |
|---|---|---|---|
| [Claude.ai Free](#claudeai-free-plan) | free plan | a Claude account | the closest result to the author's own setup |
| [Gemini app](#gemini-app) | free | a personal Google account (18+) | uploading the same ZIP, no install |
| [ChatGPT Free (Projects)](#chatgpt-free-projects) | free plan | a ChatGPT account | people who already use ChatGPT |
| [Antigravity CLI](#antigravity-cli) | free plan, weekly quota | a Google account and a terminal | an agent that can also run `steam-sort` |
| [Local and open source](#local-and-open-source-ollama--opencode-or-codex) | free, runs on your PC | a strong PC (lots of RAM or a good GPU) | privacy, no account, no limits |
| [Any other chat AI](#any-other-free-chat-ai) | free | nothing | Le Chat, DeepSeek, Qwen, Copilot... |
| [By hand](#by-hand-no-ai) | free | the CLI (optional) and some patience | no AI at all |

Whatever you pick, the input is the same: your library list, optionally your
wishlist, and your registry of approved names (an empty file at first). See
[Using it](install.md#using-it).

## Claude.ai Free plan

Claude's Free plan can use and upload skills
([Claude Help Center](https://support.claude.com/en/articles/12512180-use-skills-in-claude)).

1. Download **`steam-sort-names.zip`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest).
2. In **Settings → Capabilities**, turn on code execution and file creation.
3. **Customize → Skills → + → Create skill → Upload a skill**, and choose the ZIP
   as it comes, without unzipping it.

Free plans have message limits, so a big library may need a few sessions:
sort it saga by saga and keep your registry up to date between them.

## Gemini app

The Gemini app has skills for any personal Google account (18+), and they
replaced Gems in late 2026
([Create & manage skills](https://support.google.com/gemini/answer/17094296),
[Transfer skills from other platforms](https://support.google.com/gemini/answer/18977944)).
It accepts the same ZIP:

1. Download **`steam-sort-names.zip`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest).
2. On [gemini.google.com](https://gemini.google.com) open **Customize → Skills →
   Create → Upload**, choose the ZIP and press **Create**.
3. In a chat, type `/` and pick **steam-sort-names**, then send your lists.

## ChatGPT Free (Projects)

ChatGPT's own Skills are for Business, Enterprise and Edu workspaces, and new
Custom GPTs can't be created on personal accounts. Projects are free, though,
and take up to five files on the Free plan:

1. Download **`steam-sort-names-prompt.md`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest)
   (or run `steam-sort skill prompt -o steam-sort-names-prompt.md`).
2. Create a Project, add the file, and write in the Project instructions:
   *"Follow the attached steam-sort-names rules to give Steam games sort names."*
3. Add your library list and registry to the Project too, and ask
   *"Sort my Steam library"*.

## Antigravity CLI

Google replaced Gemini CLI with **Antigravity CLI** for free accounts in June
2026. Its free plan has a weekly quota and includes the CLI
([Antigravity plans](https://antigravity.google/docs/plans)). It reads skills
from `~/.agents/skills` (which the Antigravity app reads too) and
`~/.gemini/skills`
([where Antigravity looks for skills](https://antigravity.google/docs/customization-discovery/)),
so the default install covers it:

```bash
steam-sort skill install
```

or only the shared folder:

```bash
steam-sort skill install --for antigravity
```

Because it is an agent with a terminal, it can run `steam-sort check` and
`steam-sort plan` to verify its own answer.

## Local and open source: Ollama + OpenCode or Codex

For a setup with no account and nothing leaving your PC, run an open model with
[Ollama](https://ollama.com) and drive it with an open-source agent:

* **[OpenCode](https://opencode.ai)** reads skills from `~/.agents/skills` and
  `~/.claude/skills`, among others
  ([OpenCode: Agent Skills](https://opencode.ai/docs/skills)), and works with
  Ollama.
* **[Codex CLI](https://github.com/openai/codex)** (Apache-2.0) reads
  `~/.agents/skills` and runs local models with `codex --oss` or
  `ollama launch codex`
  ([Ollama: Codex](https://docs.ollama.com/integrations/codex)).

Install the skill into the shared folder:

```bash
steam-sort skill install --for opencode     # same folder as --for codex
```

Then start the agent on an Ollama model that can use tools, and ask it to sort
your library.

Be realistic about the hardware: the rules are long, so use a model with a
context window of **at least 64k tokens** (Ollama's own advice for Codex) and
the largest model your PC runs well. Small models follow the rules less
carefully, so always let the agent run `steam-sort check` and
`steam-sort plan`, and sort one saga at a time.

## Any other free chat AI

Any chat that takes a long message or a file (Le Chat, DeepSeek, Qwen,
Microsoft Copilot, Perplexity...) can follow the rules:

1. Download **`steam-sort-names-prompt.md`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest).
2. Start a new chat, attach the file (or paste it), and add: *"Follow these
   rules."*
3. Send your lists, a few sagas at a time if the chat is short.

Chat apps can't run the CLI, so check their answer yourself with
`steam-sort check` (see below) before you put anything into Steam.

## By hand (no AI)

The AI only makes the judgement calls. You can make them yourself, and the
free CLI does the exact checks. For each saga:

**1. List its games in the order you want**, using official names, one per
line (`fallout.txt`):

```text
Fallout
Fallout: New Vegas
Fallout 4
```

**2. Ask whether Steam already gets it right:**

```console
$ steam-sort plan fallout.txt --library library.txt
...
UNRELIABLE  'Fallout 4' vs 'Fallout: New Vegas': decided by ':'
INTRUDER    'Fallout Shelter' lands inside the saga
Verdict: rename the whole saga
```

If the verdict is *keep the official names*, you're done with this saga.

**3. Otherwise give each game a code.** Pick a prefix (`steam-sort prefix
"Half-Life"` → `Half Life`) and number the main games in order with two digits.
The short version of the rules:

| Game | Code | Example |
|---|---|---|
| main numbered game | its number, two digits | `Fallout 04` |
| game between two main ones, not the main sequel | `.5` after the earlier one | `Fallout 03.5` |
| remaster, GOTY, Definitive Edition of a game | `-1`, `-2` after that game's number | `BioShock 01-2` |
| demo or prologue of a game | `-0` (the game becomes `-1`) | `Survived By 01-0` |
| one store entry with several games | a range | `Crash Bandicoot 01-03` |
| spin-off | a dot and its title, no number | `Fallout. Shelter` |
| sub-series (two or more games of their own) | a dot, the series and its number | `Resident Evil. Revelations 01` |

Write them as `sort name -> real name` lines (`names.txt`):

```text
Fallout 01 -> Fallout
Fallout 03.5 -> Fallout: New Vegas
Fallout 04 -> Fallout 4
Fallout. Shelter -> Fallout Shelter
```

`steam-sort make "Fallout" 03.5` builds a name and rejects a malformed code.
The full rules, for the tricky cases, are in
[`algorithm.md`](../skills/steam-sort-names/references/algorithm.md).

**4. Check everything:**

```bash
steam-sort check names.txt --library library.txt
steam-sort sort --mappings names.txt
```

`check` catches repeated names, prefixes spelled two ways, clashing codes and
sagas split by another game. `sort` shows the final order as Steam will show
it.

**5. Put the names into Steam**, one by one in *Properties → Sort as*, or all at
once with `steam-sort steam apply` ([guide](apply-in-steam.md)).

Keep `names.txt` as your registry: next time you only add the new games.

### Without the CLI either

You can still do it with only Steam and a text editor. Follow the table above
and remember how Steam compares names, one character at a time:
`space < - < . < digits < letters`, ignoring case. So always use two digits
(`01` … `10`), never let a `:` or `!` decide the order, and type the prefix
exactly the same way in every game of the saga.
