"""Gate: no script may contain absolute paths tied to one person's machine.
Static analysis only: no script is executed."""
import re

import pytest

from conftest import all_script_files

FORBIDDEN = [
    re.compile(r"/Users/"),        # /Users/<user>/... (macOS)
    re.compile(r"/home/\w"),       # /home/<user>/... (Linux)
    re.compile(r"[A-Za-z]:\\\\"),  # C:\\... (Windows)
]

SCRIPTS = all_script_files()


@pytest.mark.parametrize("script", SCRIPTS, ids=[f.name for f in SCRIPTS])
def test_no_absolute_machine_paths(script):
    offending = []
    for lineno, line in enumerate(script.read_text(encoding="utf-8").splitlines(), 1):
        for pat in FORBIDDEN:
            if pat.search(line):
                offending.append(f"  L{lineno}: {line.strip()}")
                break
    assert not offending, (
        f"{script} contains hardcoded absolute paths:\n"
        + "\n".join(offending)
        + "\n\nUse an environment variable with a default relative to the repository."
    )
