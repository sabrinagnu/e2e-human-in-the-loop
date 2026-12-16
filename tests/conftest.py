"""Shared helpers for the quality gates. The repository root is found by walking up
to the first folder with `.git` or `AGENTS.md`."""
from pathlib import Path


def _find_root(start: Path) -> Path:
    p = start.resolve()
    while p != p.parent:
        if (p / ".git").exists() or (p / "AGENTS.md").exists():
            return p
        p = p.parent
    return start.resolve().parent


ROOT = _find_root(Path(__file__).parent)

SKILLS_DIR = ROOT / "skills"
SCRIPTS_DIR = ROOT / "scripts"


def all_skill_dirs():
    """Skill folders. Empty if there is no skills/ folder."""
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())


def all_script_files():
    """Every .py under scripts/ and skills/*/scripts/. Empty if there are none."""
    files = []
    if SCRIPTS_DIR.is_dir():
        files += list(SCRIPTS_DIR.rglob("*.py"))
    if SKILLS_DIR.is_dir():
        files += list(SKILLS_DIR.glob("*/scripts/*.py"))
    return sorted(f for f in files if "__pycache__" not in f.parts)
