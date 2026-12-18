"""Gate: every skill needs a SKILL.md (name + description) and a non-empty evals.json.
The name matches its folder, every link and plugin path in the skill exists, and the evals
include cases that should and should not trigger the skill.
Does not apply if there is no skills/ folder."""
import json
import re

import pytest

from conftest import ROOT, all_skill_dirs

SKILL_DIRS = all_skill_dirs()
SKILL_IDS = [d.name for d in SKILL_DIRS]


def _read_frontmatter(skill_md_text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", skill_md_text, re.DOTALL)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip().strip('"').strip("'")
    return fm


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=SKILL_IDS)
def test_skill_has_skill_md(skill_dir):
    assert (skill_dir / "SKILL.md").is_file(), f"{skill_dir.name}: missing SKILL.md"


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=SKILL_IDS)
def test_skill_frontmatter(skill_dir):
    fm = _read_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    assert fm is not None, f"{skill_dir.name}: SKILL.md has no frontmatter (--- ... ---)"
    assert fm.get("name"), f"{skill_dir.name}: frontmatter has no 'name'"
    assert fm.get("description"), f"{skill_dir.name}: frontmatter has no 'description'"


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=SKILL_IDS)
def test_skill_evals(skill_dir):
    evals_file = skill_dir / "evals" / "evals.json"
    assert evals_file.is_file(), f"{skill_dir.name}: missing evals/evals.json"
    data = json.loads(evals_file.read_text(encoding="utf-8"))
    assert isinstance(data.get("evals"), list) and data["evals"], (
        f"{skill_dir.name}: evals.json needs a non-empty 'evals' array"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=SKILL_IDS)
def test_skill_name_and_description_shape(skill_dir):
    fm = _read_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    assert fm["name"] == skill_dir.name, (
        f"{skill_dir.name}: frontmatter name {fm['name']!r} must match the folder name"
    )
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", fm["name"]), (
        f"{skill_dir.name}: the name must be lowercase words joined by hyphens"
    )
    # The open skills format caps the description at 1024 characters.
    assert len(fm["description"]) <= 1024, (
        f"{skill_dir.name}: description is {len(fm['description'])} characters; keep it under 1024"
    )


LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
# Paths into the plugin, written as ${CLAUDE_PLUGIN_ROOT}/... in SKILL.md and PLUGIN/... in references.
PLUGIN_PATH = re.compile(r"(?:\$\{CLAUDE_PLUGIN_ROOT\}|\bPLUGIN)/([\w./-]+[\w/])")


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=SKILL_IDS)
def test_skill_paths_resolve(skill_dir):
    missing = []
    for md in [skill_dir / "SKILL.md", *sorted(skill_dir.glob("references/*.md"))]:
        text = md.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            if "://" in target:
                continue
            if not (md.parent / target).exists():
                missing.append(f"{md.relative_to(ROOT)}: link {target}")
        for target in PLUGIN_PATH.findall(text):
            if not (ROOT / target).exists():
                missing.append(f"{md.relative_to(ROOT)}: plugin path {target}")
    assert not missing, "Paths that do not exist:\n  " + "\n  ".join(missing)


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=SKILL_IDS)
def test_skill_evals_shape(skill_dir):
    data = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
    assert data.get("skill_name") == skill_dir.name, f"{skill_dir.name}: evals.json skill_name"
    ids = [e.get("id") for e in data["evals"]]
    assert len(ids) == len(set(ids)), f"{skill_dir.name}: eval ids must be unique"
    for e in data["evals"]:
        for key in ("id", "prompt", "expected_output", "assertions"):
            assert e.get(key), f"{skill_dir.name}: eval {e.get('id')} has no {key!r}"
    triggers = {e.get("should_trigger", True) for e in data["evals"]}
    assert triggers == {True, False}, (
        f"{skill_dir.name}: include evals that should trigger the skill and evals that should not"
    )
