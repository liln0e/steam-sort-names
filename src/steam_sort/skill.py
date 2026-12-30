"""Install or export the bundled agent skill.

The skill (``SKILL.md`` + ``references/algorithm.md``) ships inside the
package, so ``steam-sort skill install`` works the same on Windows, macOS and
Linux without cloning the repository.

Folders follow each tool's documentation (user scope / project scope):

===========  ======================  ========================
target       user folder             project folder
===========  ======================  ========================
claude       ~/.claude/skills        <project>/.claude/skills
codex        ~/.agents/skills        <project>/.agents/skills
antigravity  ~/.agents/skills        <project>/.agents/skills
opencode     ~/.agents/skills        <project>/.agents/skills
gemini       ~/.gemini/skills        <project>/.gemini/skills
copilot      ~/.copilot/skills       <project>/.github/skills
cursor       ~/.agents/skills        <project>/.agents/skills
agents       ~/.agents/skills        <project>/.agents/skills
===========  ======================  ========================

``~/.agents/skills`` is the shared folder read by Codex, Antigravity, OpenCode,
Cursor and Gemini CLI. ``~/.gemini/skills`` is also read by Antigravity CLI.
"""

from __future__ import annotations

import shutil
import zipfile
from importlib import resources
from pathlib import Path

SKILL_NAME = "steam-sort-names"

USER_DIRS = {
    "claude": ".claude/skills",
    "codex": ".agents/skills",
    "antigravity": ".agents/skills",
    "opencode": ".agents/skills",
    "gemini": ".gemini/skills",
    "copilot": ".copilot/skills",
    "cursor": ".agents/skills",
    "agents": ".agents/skills",
}
PROJECT_DIRS = {
    "claude": ".claude/skills",
    "codex": ".agents/skills",
    "antigravity": ".agents/skills",
    "opencode": ".agents/skills",
    "gemini": ".gemini/skills",
    "copilot": ".github/skills",
    "cursor": ".agents/skills",
    "agents": ".agents/skills",
}
# "all" = every distinct folder, so each tool finds the skill in its own place.
ALL = ("claude", "agents", "gemini", "copilot")
TARGETS = tuple(USER_DIRS) + ("all",)


def skill_files() -> dict[str, bytes]:
    """Relative path -> content of every file in the bundled skill."""
    root = resources.files("steam_sort") / "skill_data"
    if not root.is_dir():  # running from a source checkout (src/ layout)
        root = Path(__file__).resolve().parents[2] / "skills" / SKILL_NAME
    out: dict[str, bytes] = {}

    def walk(node, prefix: str) -> None:
        for item in node.iterdir():
            if item.name.startswith(("_", ".")):
                continue
            rel = f"{prefix}{item.name}"
            if item.is_dir():
                walk(item, rel + "/")
            else:
                out[rel] = item.read_bytes()

    walk(root, "")
    if "SKILL.md" not in out:
        raise RuntimeError("bundled skill not found; reinstall steam-sort-names")
    return out


def destinations(target: str, project: str | Path | None = None, home: Path | None = None) -> list[Path]:
    """Skill folders to write for a target (deduplicated, in order)."""
    names = ALL if target == "all" else (target,)
    if any(n not in USER_DIRS for n in names):
        raise ValueError(f"unknown target {target!r}; choose from {', '.join(TARGETS)}")
    base = Path(project).expanduser().resolve() if project else (home or Path.home())
    table = PROJECT_DIRS if project else USER_DIRS
    seen: list[Path] = []
    for n in names:
        d = base / table[n] / SKILL_NAME
        if d not in seen:
            seen.append(d)
    return seen


def install(target: str, project=None, force: bool = False, home: Path | None = None) -> list[Path]:
    files = skill_files()
    done = []
    for dest in destinations(target, project, home):
        if dest.exists():
            if not force:
                raise FileExistsError(f"{dest} already exists (use --force to update it)")
            shutil.rmtree(dest)
        for rel, data in files.items():
            p = dest / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        done.append(dest)
    return done


def uninstall(target: str, project=None, home: Path | None = None) -> list[Path]:
    removed = []
    for dest in destinations(target, project, home):
        if (dest / "SKILL.md").exists():
            shutil.rmtree(dest)
            removed.append(dest)
    return removed


def make_zip(path: str | Path) -> Path:
    """ZIP for Claude.ai / ChatGPT uploads: the skill folder at the top level."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, data in sorted(skill_files().items()):
            info = zipfile.ZipInfo(f"{SKILL_NAME}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16  # readable by everyone once extracted
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    return path


def prompt_text() -> str:
    """Single Markdown file for chat apps without skills (ChatGPT Projects, any chat AI)."""
    files = skill_files()
    skill = files["SKILL.md"].decode("utf-8")
    if skill.startswith("---"):
        skill = skill.split("---", 2)[2].lstrip()
    rules = files["references/algorithm.md"].decode("utf-8")
    note = (
        "<!-- steam-sort-names: paste this whole file into the instructions of a "
        "chat AI or a ChatGPT Project, or upload it as a project file. -->\n\n"
    )
    return note + skill.rstrip() + "\n\n---\n\n" + rules.rstrip() + "\n"
