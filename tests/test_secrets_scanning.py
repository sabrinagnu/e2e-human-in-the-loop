"""Gate: the secrets scan (gitleaks) must be wired up and working.

The fake secret is built from parts at runtime, so this file never contains a
pattern that gitleaks would flag."""
import base64
import os
import shutil
import subprocess

import pytest

from conftest import ROOT

PRE_COMMIT = ROOT / ".githooks" / "pre-commit"
GITLEAKS_CONFIG = ROOT / ".gitleaks.toml"
CI_CONFIG = ROOT / ".gitlab-ci.yml"

GITLEAKS = shutil.which("gitleaks")


# --- Wiring --------------------------------------------

def test_gitleaks_config_exists():
    assert GITLEAKS_CONFIG.is_file(), (
        ".gitleaks.toml is missing from the repository root."
    )


def test_pre_commit_invokes_gitleaks():
    assert PRE_COMMIT.is_file(), ".githooks/pre-commit is missing"
    body = PRE_COMMIT.read_text(encoding="utf-8")
    assert "gitleaks" in body, (
        "the pre-commit hook does not call gitleaks — the local "
        "secrets scan is not wired up."
    )


def test_ci_has_secrets_scan_job():
    assert CI_CONFIG.is_file(), ".gitlab-ci.yml is missing"
    body = CI_CONFIG.read_text(encoding="utf-8")
    assert "secrets_scan:" in body and "gitleaks" in body, (
        "the CI pipeline has no secrets_scan job with gitleaks — "
        "the mandatory gate is missing."
    )


# --- Real detection ----------------------------------

@pytest.mark.skipif(GITLEAKS is None, reason="gitleaks is not installed")
def test_gitleaks_detects_planted_secret(tmp_path):
    # Built from parts so that the full string never appears in this file.
    begin = "-----BEGIN " + "PRIVATE KEY" + "-----"
    end = "-----END " + "PRIVATE KEY" + "-----"
    body = base64.b64encode(os.urandom(64)).decode()
    (tmp_path / "leak.txt").write_text(f"{begin}\n{body}\n{end}\n", encoding="utf-8")

    result = subprocess.run(
        [GITLEAKS, "dir", str(tmp_path), "--no-banner", "--redact", "--exit-code", "1"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0, (
        "gitleaks did NOT detect the planted secret — the scan is not "
        f"working.\nstdout: {result.stdout}\nstderr: {result.stderr}"
    )


@pytest.mark.skipif(GITLEAKS is None, reason="gitleaks is not installed")
def test_gitleaks_passes_clean_dir(tmp_path):
    (tmp_path / "clean.txt").write_text("just harmless text\n", encoding="utf-8")
    result = subprocess.run(
        [GITLEAKS, "dir", str(tmp_path), "--no-banner", "--exit-code", "1"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (
        "gitleaks flagged a clean folder (false positive)."
        f"\nstdout: {result.stdout}\nstderr: {result.stderr}"
    )
