"""Gate: saved login sessions (playwright/.auth/) are ignored by git, so a live session
can never be committed by accident."""
import shutil
import subprocess

import pytest

from conftest import ROOT


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_saved_sessions_are_ignored():
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", "playwright/.auth/user.json"],
        cwd=ROOT,
        capture_output=True,
    )
    assert result.returncode == 0, "Add 'playwright/.auth/' to .gitignore: it holds live sessions"
