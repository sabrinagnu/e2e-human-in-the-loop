"""Gate: CLAUDE.md and GEMINI.md must match AGENTS.md, the only editable source."""
import importlib.util

import pytest

from conftest import ROOT

GEN = ROOT / "scripts" / "sync_agent_context.py"


@pytest.mark.skipif(not GEN.is_file(), reason="no scripts/sync_agent_context.py")
def test_source_exists():
    assert (ROOT / "AGENTS.md").is_file(), "AGENTS.md is missing"


@pytest.mark.skipif(not GEN.is_file(), reason="no scripts/sync_agent_context.py")
def test_derived_files_in_sync():
    spec = importlib.util.spec_from_file_location("sync_agent_context", GEN)
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)

    expected = sync.render((ROOT / "AGENTS.md").read_text(encoding="utf-8"))
    drift = []
    for filename in sync.TARGETS:
        path = ROOT / filename
        current = path.read_text(encoding="utf-8") if path.is_file() else ""
        if current != expected:
            drift.append(filename)
    assert not drift, (
        "These files are out of sync with AGENTS.md: "
        + ", ".join(drift)
        + ". Run: python3 scripts/sync_agent_context.py"
    )
