import zipfile

import pytest

from steam_sort import skill
from steam_sort.cli import main


def test_bundled_skill_files():
    files = skill.skill_files()
    assert {"SKILL.md", "references/algorithm.md"} <= set(files)
    head = files["SKILL.md"].decode("utf-8").split("---")[1]
    desc = next(line for line in head.splitlines() if line.startswith("description:"))
    assert len(desc.split(":", 1)[1].strip()) <= 200  # Claude.ai limit
    assert "name: steam-sort-names" in head


def test_destinations(tmp_path):
    d = skill.destinations("all", home=tmp_path)
    assert [p.relative_to(tmp_path).as_posix() for p in d] == [
        ".claude/skills/steam-sort-names",
        ".agents/skills/steam-sort-names",
        ".gemini/skills/steam-sort-names",
        ".copilot/skills/steam-sort-names",
    ]
    for shared in ("cursor", "antigravity", "opencode"):
        assert skill.destinations(shared, home=tmp_path) == skill.destinations("codex", home=tmp_path)
    p = skill.destinations("copilot", project=tmp_path)[0]
    assert p.relative_to(tmp_path).as_posix() == ".github/skills/steam-sort-names"
    with pytest.raises(ValueError):
        skill.destinations("nope", home=tmp_path)


def test_install_update_uninstall(tmp_path):
    [dest] = skill.install("claude", home=tmp_path)
    assert (dest / "SKILL.md").is_file() and (dest / "references" / "algorithm.md").is_file()
    with pytest.raises(FileExistsError):
        skill.install("claude", home=tmp_path)
    skill.install("claude", home=tmp_path, force=True)
    assert skill.uninstall("claude", home=tmp_path) == [dest]
    assert not dest.exists()


def test_project_install_via_cli(tmp_path, capsys):
    assert main(["skill", "install", "--for", "codex", "--project", str(tmp_path)]) == 0
    assert (tmp_path / ".agents" / "skills" / "steam-sort-names" / "SKILL.md").is_file()
    assert main(["skill", "install", "--for", "codex", "--project", str(tmp_path)]) == 1


def test_zip_has_folder_at_top(tmp_path):
    z = zipfile.ZipFile(skill.make_zip(tmp_path / "s.zip"))
    names = z.namelist()
    assert "steam-sort-names/SKILL.md" in names
    assert all(n.startswith("steam-sort-names/") for n in names)


def test_prompt_is_one_file():
    text = skill.prompt_text()
    assert "name: steam-sort-names" not in text  # frontmatter removed
    assert "# Steam sort names" in text and "## Codes" in text
