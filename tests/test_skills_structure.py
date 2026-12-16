"""Gate: every skill needs a SKILL.md (name + description) and a non-empty evals.json.
Does not apply if there is no skills/ folder."""
import json
import re

import pytest

from conftest import all_skill_dirs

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
