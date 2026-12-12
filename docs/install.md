# Install guide

steam-sort-names has two parts. Pick what you need:

* **The skill** (`SKILL.md` + the full rules): what your AI reads to sort your
  library. This is the main part.
* **The `steam-sort` CLI** (optional but recommended): a tiny Python program
  that installs the skill for you and lets agents that can run commands check
  their own work.

| Your AI | How it gets the skill | Jump to |
|---|---|---|
| **Claude Code** (terminal, desktop app, IDE) | skill folder | [Claude Code](#claude-code) |
| **Claude.ai** and the Claude desktop app | upload a ZIP | [Claude.ai](#claudeai-and-the-claude-apps) |
| **ChatGPT** | upload a ZIP, or a Custom GPT / Project | [ChatGPT](#chatgpt) |
| **OpenAI Codex** (CLI, IDE extension, ChatGPT desktop) | skill folder | [Codex](#openai-codex) |
| **Gemini CLI** | skill folder or `gemini skills install` | [Gemini CLI](#gemini-cli) |
| **Gemini app** (gemini.google.com) | a Gem | [Gemini app](#gemini-app-gems) |
| **GitHub Copilot** (VS Code, Visual Studio, Copilot CLI) | skill folder | [Copilot](#github-copilot) |
| **Cursor** | skill folder | [Cursor](#cursor) |
| Any other chat AI (Le Chat, Grok, DeepSeek, Perplexity, Copilot app...) | one Markdown file | [Any other AI](#any-other-ai) |

Every tool on the list reads the same open [Agent Skills](https://agentskills.io)
format, so the files are identical everywhere: only the folder changes.

---

## Step 1 · Install the CLI (Windows, macOS, Linux)

The easiest way is [uv](https://docs.astral.sh/uv/). It downloads Python by
itself if you do not have it, and keeps the tool in its own environment.

**Windows** (PowerShell):

```powershell
winget install --id astral-sh.uv -e
```

**macOS** (Terminal):

```bash
brew install uv
```

**Linux**:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close and reopen the terminal, then, on any system:

```bash
uv tool install https://github.com/liln0e/steam-sort-names/archive/refs/heads/main.zip
steam-sort --version
```

To update later, run the same line with `--reinstall` added
(`uv tool install --reinstall https://...`). To remove it:
`uv tool uninstall steam-sort-names`.

<details>
<summary>Prefer pip or pipx?</summary>

You need Python 3.10 or newer (Windows: `winget install Python.Python.3.13`,
macOS: `brew install python`, Debian/Ubuntu: `sudo apt install python3 pipx`).

```bash
pipx install https://github.com/liln0e/steam-sort-names/archive/refs/heads/main.zip
```

or, inside a virtual environment:

```bash
python -m pip install https://github.com/liln0e/steam-sort-names/archive/refs/heads/main.zip
```

On Windows use `py` instead of `python` if `python` is not found.
</details>

<details>
<summary>No CLI at all?</summary>

Download **`steam-sort-names.zip`** from the
[latest release](https://github.com/liln0e/steam-sort-names/releases/latest).
It contains the skill folder. Wherever this guide says
`steam-sort skill install`, unzip it into the folder from the table in
[Where the files go](#where-the-files-go) instead.
</details>

## Step 2 · Give the skill to your AI

`steam-sort skill install` copies the skill to the folder each tool reads. With
no options it installs it for **Claude Code, Codex, Gemini CLI, Copilot and
Cursor at once**:

```bash
steam-sort skill install
```

Use `--for <tool>` to install only one, `--project <folder>` to install it in a
project instead of your user folder, `--force` to update it, and
`steam-sort skill uninstall` to remove it. `steam-sort skill where --for <tool>`
prints the folder without touching anything.

### Claude Code

```bash
steam-sort skill install --for claude
```

Start a new session. Claude Code loads skills from `~/.claude/skills/` and
uses this one when you ask about sorting your Steam library. You can also call
it directly with `/steam-sort-names`.

### Claude.ai and the Claude apps

Skills you upload are saved to your account, so they work on claude.ai and in the Claude desktop app.

1. Get the ZIP: download **`steam-sort-names.zip`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest),
   or build it with `steam-sort skill zip`.
2. Make sure code execution is on: **Settings → Capabilities**.
3. Go to **Customize → Skills**, press **+**, then **Create skill → Upload a
   skill**, and choose the ZIP.

Do not unzip it first: Claude expects the ZIP with the `steam-sort-names`
folder inside.

### ChatGPT

**With Skills** (where your plan has them): open **Skills → Create → Upload
from your computer** and choose **`steam-sort-names.zip`** (from the release or
`steam-sort skill zip`). Then mention it with `@steam-sort-names` or just ask.

**Without Skills**, use a Custom GPT or a Project:

1. Get the single-file version: **`steam-sort-names-prompt.md`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest),
   or `steam-sort skill prompt -o steam-sort-names-prompt.md`.
2. *Custom GPT*: **Explore GPTs → Create → Configure**, upload the file under
   **Knowledge** and write in **Instructions**: "Follow the attached
   steam-sort-names rules to give Steam games sort names."
   *Project*: create a Project, add the file, and paste the same line in the
   Project instructions.

### OpenAI Codex

Codex (CLI, IDE extension and the Codex tab of the ChatGPT desktop app) reads
`~/.agents/skills/`:

```bash
steam-sort skill install --for codex
```

Run `/skills` in Codex to check it is there, or mention it with
`$steam-sort-names`.

### Gemini CLI

```bash
steam-sort skill install --for gemini
```

or let Gemini CLI fetch it from GitHub:

```bash
gemini skills install https://github.com/liln0e/steam-sort-names.git --path skill/steam-sort-names
```

Check with `/skills list`. Gemini asks for your permission the first time it
activates a skill.

### Gemini app (Gems)

1. Get **`steam-sort-names-prompt.md`** (release page, or
   `steam-sort skill prompt -o steam-sort-names-prompt.md`).
2. On gemini.google.com open **Gems → New Gem**, give it a name, add the file
   under **Knowledge** and write in the instructions: "Follow the attached
   steam-sort-names rules to give Steam games sort names."

### GitHub Copilot

```bash
steam-sort skill install --for copilot
```

That writes `~/.copilot/skills/`. For one repository only, use
`steam-sort skill install --for copilot --project .`, which writes
`.github/skills/` so everyone on the repo gets it. Use Copilot Chat in agent
mode, or Copilot CLI.

### Cursor

```bash
steam-sort skill install --for cursor
```

Cursor reads the shared `~/.agents/skills/` folder (the same one as Codex).

### Any other AI

Any assistant that accepts custom instructions, a system prompt or knowledge
files can follow the rules:

```bash
steam-sort skill prompt -o steam-sort-names-prompt.md
```

Paste the file into the instructions (or attach it), then send your lists. Chat
apps cannot run the CLI, so they apply the reliability checks by hand. That is
fine: the rules explain how.

---

## Where the files go

`~` is your user folder: `C:\Users\<you>` on Windows, `/Users/<you>` on macOS,
`/home/<you>` on Linux.

| Tool | Your user folder | One project only |
|---|---|---|
| Claude Code | `~/.claude/skills/steam-sort-names/` | `.claude/skills/steam-sort-names/` |
| Codex, Cursor (shared) | `~/.agents/skills/steam-sort-names/` | `.agents/skills/steam-sort-names/` |
| Gemini CLI | `~/.gemini/skills/steam-sort-names/` (also reads `~/.agents/skills/`) | `.gemini/skills/steam-sort-names/` |
| GitHub Copilot | `~/.copilot/skills/steam-sort-names/` | `.github/skills/steam-sort-names/` |

Each folder holds `SKILL.md` and `references/algorithm.md`.

**Manual copy** from a clone or the unzipped release:

```powershell
# Windows (PowerShell)
Copy-Item -Recurse skill\steam-sort-names "$env:USERPROFILE\.claude\skills\"
```

```bash
# macOS / Linux
mkdir -p ~/.claude/skills && cp -r skill/steam-sort-names ~/.claude/skills/
```

## Using it

Ask your AI something like *"Sort my Steam library"* and give it:

1. your library list (game names, ideally with store links, in the order Steam
   shows them);
2. your wishlist (optional);
3. your registry of approved names, if you already have one (start with an
   empty file: approved names go there as you accept them).

It answers with a block of `sort name -> real name` lines, plus the games that
keep their name, the skipped ones and any doubts. In Steam, right-click a game
→ **Properties** → **Sort as** and paste the sort name. For many games at once,
and to order the wishlist the same way, see
[Putting the names into Steam](apply-in-steam.md).

## What has been tested

I'd rather say what I've checked than promise it works everywhere. Last
review: December 2026.

**Tested**

| What | How |
|---|---|
| The CLI on Windows, macOS and Linux | Automated tests on every push, with Python 3.10 and 3.13 |
| `steam-sort skill install` / `uninstall` / `where` | Automated tests on all three systems, plus by hand on Windows |
| `steam-sort skill zip` | Checked that the ZIP has the `steam-sort-names/` folder at the top, as Claude.ai expects |
| Installing the CLI with uv from GitHub | By hand on Windows (install and `--reinstall` update) |
| `steam-sort steam` and `wishlist` | Automated tests with a fake Steam folder; read-only on my real library (Windows). Details in [its guide](apply-in-steam.md#what-has-been-tested) |
| The rules themselves | Used for real on my own library (about 540 games) as the instructions of a Claude Project, through eight full test runs |

**Not tested yet**

The packaged skill has not been tried inside each AI. The folders and steps in
this guide come from each tool's official documentation:

| AI | Source |
|---|---|
| Claude Code, Claude.ai | [Claude Help Center](https://support.claude.com/en/articles/12512180-use-skills-in-claude) |
| ChatGPT, Codex | [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills), [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| Gemini CLI | [Gemini CLI: Agent Skills](https://geminicli.com/docs/cli/skills/). `gemini skills install` has not been run. |
| GitHub Copilot | [VS Code: Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) |
| Cursor | [Cursor: Agent Skills](https://cursor.com/docs/skills) |
| Gems, Custom GPTs and other chat AIs | Not tested with the prompt file |

These tools change often. If you try the skill in one of them, whether it works
or not, please [open an issue](https://github.com/liln0e/steam-sort-names/issues)
and tell me, and I'll update this table.

## Troubleshooting

* **The AI does not use the skill.** Start a new session, or name it
  (`/steam-sort-names` in Claude Code, `$steam-sort-names` in Codex,
  `@steam-sort-names` in ChatGPT). Check that the file is called exactly
  `SKILL.md`.
* **Claude.ai rejects the ZIP.** Upload the ZIP as it comes, without
  unzipping, and make sure code execution is on.
* **`steam-sort` not found.** Close and reopen the terminal after installing
  uv or pipx, or run `uv tool update-shell` / `pipx ensurepath`.
* **Updating.** Reinstall the CLI, then run `steam-sort skill install --force`.
