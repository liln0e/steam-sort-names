# Install guide

steam-sort-names has two parts. Pick what you need:

* **The skill** (`SKILL.md` + the full rules): what your AI reads to sort your
  library. This is the main part.
* **The `steam-sort` CLI** (optional but recommended): a tiny Python program
  that installs the skill for you and lets agents that can run commands check
  their own work.

| Your AI | How it gets the skill | Jump to |
|---|---|---|
| **Claude Code** (terminal, desktop app, IDE) | plugin that updates itself, or skill folder | [Claude Code](#claude-code) |
| **Claude.ai** and the Claude desktop app | plugin that updates itself, or upload a ZIP | [Claude.ai](#claudeai-and-the-claude-apps) |
| **ChatGPT** | a Project (any plan), or a ZIP in Skills (Business, Enterprise, Edu) | [ChatGPT](#chatgpt) |
| **OpenAI Codex** (CLI, IDE extension, ChatGPT desktop) | skill folder | [Codex](#openai-codex) |
| **Antigravity** (CLI and app; replaced Gemini CLI) | skill folder | [Antigravity](#antigravity-cli-and-app) |
| **Gemini app** (gemini.google.com) | upload the ZIP as a skill | [Gemini app](#gemini-app) |
| **GitHub Copilot** (VS Code, Visual Studio, Copilot CLI) | skill folder | [Copilot](#github-copilot) |
| **Cursor** | skill folder | [Cursor](#cursor) |
| **OpenCode** (open source, works with local models) | skill folder | [OpenCode](#opencode) |
| Any other chat AI (Le Chat, Grok, DeepSeek, Perplexity, Copilot app...) | one Markdown file | [Any other AI](#any-other-ai) |

**No paid AI?** Most of these have a free plan, and the skill also runs on
local open-source models or entirely by hand:
[Use it for free, or by hand](free-and-manual.md).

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

You need Python 3.10 or newer (Windows: `winget install Python.Python.3.14`,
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
no options it installs it for **Claude Code, Codex, Antigravity, OpenCode,
Copilot and Cursor at once** (and the Gemini CLI folder):

```bash
steam-sort skill install
```

Use `--for <tool>` to install only one, `--project <folder>` to install it in a
project instead of your user folder, `--force` to update it, and
`steam-sort skill uninstall` to remove it. `steam-sort skill where --for <tool>`
prints the folder without touching anything.

### Claude Code

**As a plugin (updates itself).** In a Claude Code session:

```text
/plugin marketplace add liln0e/steam-sort-names
/plugin install steam-sort-names@liln0e
```

Then turn on updates, once: run `/plugin`, open **Marketplaces**, choose
**liln0e** and enable auto-update. Claude Code leaves it off for most
marketplaces that are not Anthropic's. From then on it looks for a new version
while you use it, and loads it the next time you start it. Run
`/reload-plugins` to load a downloaded update right away. Call the skill with
`/steam-sort-names:steam-sort-names`, or just ask about sorting your Steam
library.

If you had the skill folder from before, [remove it](#only-one-copy).

**As a skill folder (you update it).**

```bash
steam-sort skill install --for claude
```

Start a new session. Claude Code loads skills from `~/.claude/skills/` and
uses this one when you ask about sorting your Steam library. You can also call
it directly with `/steam-sort-names`.

### Claude.ai and the Claude apps

Both ways are saved to your account, so they work on claude.ai and in the Claude desktop app.

**As a plugin (updates itself).**

1. Go to [**Customize → Plugins**](https://claude.ai/customize/plugins) and
   choose **Add → Add marketplace**.
2. Enter `liln0e/steam-sort-names`, then add the **Steam Sort Names** plugin.
3. Turn on **Sync automatically** for that marketplace. **Check for updates**
   gets the latest version at any time.

Claude Code also loads the plugins of your account when you sign in with it, so
you do not need to install it there too. If you had uploaded the ZIP before,
[remove it](#only-one-copy).

**As a ZIP (you update it).**

1. Get the ZIP: download **`steam-sort-names.zip`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest),
   or build it with `steam-sort skill zip`.
2. Make sure code execution is on: **Settings → Capabilities**.
3. Go to **Customize → Skills**, press **+**, then **Create skill → Upload a
   skill**, and choose the ZIP.

Do not unzip it first: Claude expects the ZIP with the `steam-sort-names`
folder inside.

### ChatGPT

**With a Project** (every plan, Free included):

1. Get the single-file version: **`steam-sort-names-prompt.md`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest),
   or `steam-sort skill prompt -o steam-sort-names-prompt.md`.
2. Create a Project, add the file, and write in the Project instructions:
   "Follow the attached steam-sort-names rules to give Steam games sort names."

New Custom GPTs can no longer be created on personal accounts, so use a Project
instead.

**With Skills** (Business, Enterprise and Edu workspaces): open **Plugins** in
the sidebar, go to the **Skills** tab, choose **Create → Upload from your
computer** and pick **`steam-sort-names.zip`** (from the release or
`steam-sort skill zip`). ChatGPT scans it before it becomes available.

### OpenAI Codex

Codex (CLI, IDE extension and the Codex tab of the ChatGPT desktop app) reads
`~/.agents/skills/`:

```bash
steam-sort skill install --for codex
```

Run `/skills` in Codex to check it is there, or mention it with
`$steam-sort-names`.

### Antigravity (CLI and app)

Antigravity replaced Gemini CLI for free and Google AI subscriptions in June
2026. It reads personal skills from `~/.agents/skills` (CLI and app) and
`~/.gemini/skills` (CLI only), so the default install already covers it:

```bash
steam-sort skill install --for antigravity
```

For one project, add `--project .`: Antigravity reads `.agents/skills/` in the
workspace.

**Gemini CLI** still runs with a paid Gemini API key and reads
`~/.gemini/skills` and `~/.agents/skills`; `steam-sort skill install --for gemini`
writes the first one.

### Gemini app

Skills replaced Gems in the Gemini app, and they accept the same ZIP:

1. Get **`steam-sort-names.zip`** from the
   [latest release](https://github.com/liln0e/steam-sort-names/releases/latest)
   (or `steam-sort skill zip`).
2. On gemini.google.com open **Customize → Skills → Create → Upload**, choose
   the ZIP and press **Create**.
3. In a chat, type `/` and pick **steam-sort-names**.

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

### OpenCode

```bash
steam-sort skill install --for opencode
```

[OpenCode](https://opencode.ai) is open source and works with local models
through Ollama. It reads `~/.agents/skills/` (and `~/.claude/skills/`), so the
default install covers it too. Running it fully offline is explained in
[Use it for free, or by hand](free-and-manual.md#local-and-open-source-ollama--opencode-or-codex).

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

## Keeping it up to date

The skill knows its own version. When it sorts for you and the AI can open web
pages (or run `steam-sort`), it compares that number with the one on GitHub
and, if there is a newer version, tells you in one line at the end. It never
updates anything: that is your decision. If the AI cannot check, it says
nothing and sorts as usual. Do not want the notice? Tell your AI not to check.

| Your AI | New versions | How to update |
|---|---|---|
| Claude Code, plugin | install themselves once you enable auto-update | by hand: `claude plugin update steam-sort-names@liln0e` |
| Claude.ai and desktop app, plugin | install themselves with **Sync automatically** | by hand: **Check for updates** |
| Claude Code (skill folder), Codex, Antigravity, Gemini CLI, OpenCode, Copilot, Cursor | the AI tells you, if it can go online | the two commands below |
| Claude.ai (ZIP), Gemini app, ChatGPT Skills | the AI tells you, if it can go online | upload the ZIP of the [latest release](https://github.com/liln0e/steam-sort-names/releases/latest) and remove the old one |
| ChatGPT Projects and any other chat AI | the AI tells you, if it can go online | replace the prompt file with the one of the [latest release](https://github.com/liln0e/steam-sort-names/releases/latest) |
| The `steam-sort` CLI | `steam-sort update-check` | the first command below (the plugin does not include the CLI) |

All of this is the same on Windows, macOS and Linux. Copies from before this
notice existed (0.7.0 and older) cannot tell you: update them once by hand.

```bash
uv tool install --reinstall https://github.com/liln0e/steam-sort-names/archive/refs/heads/main.zip
steam-sort skill install --force
```

`steam-sort update-check` lists the CLI and every skill folder it finds in your
user folder, and says which ones are old. It only downloads
[one small file](https://raw.githubusercontent.com/liln0e/steam-sort-names/main/.claude-plugin/plugin.json)
from GitHub and sends nothing about you.

The second command above updates the skill folders of every tool, Claude Code included.
If you use the plugin, name only the tools you need, such as
`steam-sort skill install --for codex --force`.

A plugin update arrives when a new version is released, not with every change
in this repository.

**What about `winget upgrade --all`?** It does not update this project.
winget only updates programs that it knows, and only when someone runs it. It
does keep uv up to date if you installed uv with winget.

### Only one copy

The plugin does not replace a copy you installed another way. Claude would see
both, and the old one would stay out of date. After installing the plugin,
remove the other copy:

* **Skill folder in Claude Code**: `steam-sort skill uninstall --for claude`,
  or delete `~/.claude/skills/steam-sort-names/`.
* **ZIP in Claude.ai**: go to **Customize → Skills** and delete the
  `steam-sort-names` skill you uploaded.

If the plugin is both in your Claude account and installed from Claude Code,
Claude Code loads its own and skips the one from your account.

## Where the files go

`~` is your user folder: `C:\Users\<you>` on Windows, `/Users/<you>` on macOS,
`/home/<you>` on Linux.

| Tool | Your user folder | One project only |
|---|---|---|
| Claude Code | `~/.claude/skills/steam-sort-names/` | `.claude/skills/steam-sort-names/` |
| Codex, Antigravity, OpenCode, Cursor (shared) | `~/.agents/skills/steam-sort-names/` | `.agents/skills/steam-sort-names/` |
| Gemini CLI (also read by Antigravity CLI) | `~/.gemini/skills/steam-sort-names/` | `.gemini/skills/steam-sort-names/` |
| GitHub Copilot | `~/.copilot/skills/steam-sort-names/` | `.github/skills/steam-sort-names/` |

Each folder holds `SKILL.md` and `references/algorithm.md`.

**Manual copy** from a clone or the unzipped release:

```powershell
# Windows (PowerShell)
Copy-Item -Recurse skills\steam-sort-names "$env:USERPROFILE\.claude\skills\"
```

```bash
# macOS / Linux
mkdir -p ~/.claude/skills && cp -r skills/steam-sort-names ~/.claude/skills/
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
| The CLI on Windows, macOS and Linux | Automated tests on every push, with Python 3.10 and 3.14 |
| `steam-sort skill install` / `uninstall` / `where` | Automated tests on all three systems, plus by hand on Windows |
| The Claude Code plugin | By hand on Linux: installing it from a copy of this repository, and updating it when the version number changes. The background auto-update and the plugin on Claude.ai follow the official docs and are not tested yet |
| `steam-sort update-check` | Automated tests on all three systems with simulated answers from GitHub |
| `steam-sort skill zip` | Checked that the ZIP has the `steam-sort-names/` folder at the top, as Claude.ai expects |
| Installing the CLI with uv from GitHub | By hand on Windows (install and `--reinstall` update) |
| `steam-sort steam` and `wishlist` | Automated tests with a fake Steam folder; read-only on my real library (Windows). Details in [its guide](apply-in-steam.md#what-has-been-tested) |
| The rules themselves | Used for real on my own library (about 540 games) as the instructions of a Claude Project, through eight full test runs |

**Not tested yet**

The packaged skill has not been tried inside each AI. The folders and steps in
this guide come from each tool's official documentation:

| AI | Source |
|---|---|
| Claude Code, Claude.ai | [Claude Help Center](https://support.claude.com/en/articles/12512180-use-skills-in-claude), [Plugins in Claude](https://claude.com/docs/plugins/overview), [Plugins in Claude Code](https://code.claude.com/docs/en/plugins/install) |
| ChatGPT, Codex | [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills), [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), [ChatGPT Free plan](https://help.openai.com/en/articles/9275245-using-chatgpt-s-free-plan) |
| Antigravity, Gemini CLI | [Antigravity: customization discovery](https://antigravity.google/docs/customization-discovery/), [Gemini CLI: Agent Skills](https://geminicli.com/docs/cli/skills/) |
| Gemini app | [Create & manage skills](https://support.google.com/gemini/answer/17094296), [Transfer skills from other platforms](https://support.google.com/gemini/answer/18977944) |
| OpenCode | [OpenCode: Agent Skills](https://opencode.ai/docs/skills) |
| GitHub Copilot | [VS Code: Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) |
| Cursor | [Cursor: Agent Skills](https://cursor.com/docs/skills) |
| ChatGPT Projects and other chat AIs | Not tested with the prompt file |
| The new-version notice inside each AI | Not tested; it depends on the AI being able to open web pages |
| Local models (Ollama) | Not tested; see the hardware notes in [the free guide](free-and-manual.md#local-and-open-source-ollama--opencode-or-codex) |

These tools change often. If you try the skill in one of them, whether it works
or not, please [open an issue](https://github.com/liln0e/steam-sort-names/issues)
and tell me, and I'll update this table.

## Troubleshooting

* **The AI does not use the skill.** Start a new session, or name it
  (`/steam-sort-names` in Claude Code and the Gemini app, `$steam-sort-names`
  in Codex). Check that the file is called exactly
  `SKILL.md`.
* **Claude.ai rejects the ZIP.** Upload the ZIP as it comes, without
  unzipping, and make sure code execution is on.
* **`steam-sort` not found.** Close and reopen the terminal after installing
  uv or pipx, or run `uv tool update-shell` / `pipx ensurepath`.
* **Updating.** See [Keeping it up to date](#keeping-it-up-to-date).
* **The skill appears twice, or an old version answers.** See
  [Only one copy](#only-one-copy).
