"""Gate: every third-party dependency the scripts import must be in requirements.txt.
Static analysis only: no script is executed."""
import ast
import re
import sys

import pytest

from conftest import ROOT, all_script_files

# import name -> distribution name in requirements.txt
IMPORT_TO_DIST = {
    "PIL": "pillow",
    "yaml": "pyyaml",
}


def _normalize(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def _declared_packages():
    req = ROOT / "requirements.txt"
    if not req.is_file():
        return set()
    pkgs = set()
    for line in req.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        name = re.split(r"[<>=!~;\[ ]", line, 1)[0]
        if name:
            pkgs.add(_normalize(name))
    return pkgs


def _local_module_names():
    return {f.stem for f in all_script_files()}


def _third_party_imports():
    stdlib = set(sys.stdlib_module_names)
    local = _local_module_names()
    found = {}
    for f in all_script_files():
        tree = ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [node.module.split(".")[0]]
            for m in mods:
                if m in stdlib or m in local:
                    continue
                found.setdefault(m, []).append(f.name)
    return found


THIRD_PARTY = _third_party_imports()


@pytest.mark.parametrize("import_name", sorted(THIRD_PARTY), ids=sorted(THIRD_PARTY))
def test_third_party_import_is_declared(import_name):
    declared = _declared_packages()
    dist = _normalize(IMPORT_TO_DIST.get(import_name, import_name))
    users = ", ".join(sorted(set(THIRD_PARTY[import_name])))
    assert dist in declared, (
        f"'{import_name}' (used by {users}) is not declared in requirements.txt "
        f"as '{dist}'. Add it or update IMPORT_TO_DIST."
    )
