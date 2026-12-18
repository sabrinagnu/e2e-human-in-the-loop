"""Gate: every file that states the release version agrees with VERSION, and the Claude Code
plugin manifests have the shape Claude Code expects.

A version kept in several files drifts silently: the plugin would install as one version while
package.json says another. This gate compares them on every run."""
import json

import pytest

from conftest import ROOT

VERSION_FILE = ROOT / "VERSION"
CLAUDE_PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"

# Files whose top-level "version" must match VERSION.
VERSIONED_JSON = ["package.json", "plugin.json", ".claude-plugin/plugin.json"]


def _json(path):
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    return json.loads(path.read_text(encoding="utf-8"))


def _version():
    assert VERSION_FILE.is_file(), "VERSION is missing"
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    assert version, "VERSION is empty"
    return version


@pytest.mark.parametrize("relative", VERSIONED_JSON)
def test_version_matches_version_file(relative):
    found = _json(ROOT / relative).get("version")
    assert found == _version(), (
        f"{relative} says version {found!r} but VERSION says {_version()!r}. "
        "Update every file listed in AGENTS.md when you release."
    )


def test_changelog_has_an_entry_for_the_version():
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## {_version()}" in changelog, f"CHANGELOG.md has no '## {_version()}' section"


def test_claude_plugin_author_is_an_object():
    author = _json(CLAUDE_PLUGIN).get("author")
    assert isinstance(author, dict) and author.get("name"), (
        '.claude-plugin/plugin.json: "author" must be an object with a "name", '
        'such as {"name": "..."}. Claude Code does not accept a plain string there.'
    )


def test_marketplace_lists_this_plugin():
    plugin_name = _json(CLAUDE_PLUGIN).get("name")
    market = _json(MARKETPLACE)
    owner = market.get("owner")
    assert isinstance(owner, dict) and owner.get("name"), 'marketplace.json: "owner" needs a "name"'
    entries = [p for p in market.get("plugins", []) if p.get("name") == plugin_name]
    assert entries, f"marketplace.json does not list the plugin {plugin_name!r}"
    entry = entries[0]
    assert entry.get("source") in (".", "./"), (
        'marketplace.json: the plugin lives at the repository root, so its "source" is "./"'
    )
    # plugin.json wins over the entry, so a second version here could only drift.
    assert "version" not in entry, (
        'marketplace.json: leave "version" out of the plugin entry; .claude-plugin/plugin.json holds it'
    )

