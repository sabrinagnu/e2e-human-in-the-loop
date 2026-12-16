"""Gate: every script must parse. Uses ast.parse, so nothing is executed."""
import ast

import pytest

from conftest import all_script_files

SCRIPTS = all_script_files()


@pytest.mark.parametrize("script", SCRIPTS, ids=[f.name for f in SCRIPTS])
def test_script_parses(script):
    source = script.read_text(encoding="utf-8")
    try:
        ast.parse(source, filename=str(script))
    except SyntaxError as exc:
        pytest.fail(f"{script}: syntax error on line {exc.lineno}: {exc.msg}")
