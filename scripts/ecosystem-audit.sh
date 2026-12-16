#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# ecosystem-audit.sh — repository integrity audit: structure, syntax and skills.
# Same checks as the `validate` stage in CI. Missing folders are skipped.
#
# Usage:  bash scripts/ecosystem-audit.sh   (from the repository root)
# Exit code: 0 if everything passes, 1 otherwise.
# ─────────────────────────────────────────────────────────────────────────────
set -uo pipefail

# Paths excluded from every scan
PRUNE=(-path './.venv/*' -o -path './.git/*' -o -path './data/*' -o -path '*/__pycache__/*' -o -path './node_modules/*')

fail_total=0
section() { echo ""; echo "=== $1 ==="; }

# ── 1. Markdown: every .md needs a level 1 heading ──────────────────
section "[1/5] Markdown headings"
errs=0
while IFS= read -r f; do
  grep -qE "^# .+" "$f" || { echo "FAIL: $f — no level 1 heading (# Title)"; errs=$((errs+1)); }
done < <(find . -name "*.md" -type f \( "${PRUNE[@]}" \) -prune -o -name "*.md" -type f -print)
[ "$errs" -eq 0 ] && echo "OK" || fail_total=$((fail_total+errs))

# ── 2. Shell: bash syntax ─────────────────────────────────────────────────
section "[2/5] Shell syntax"
errs=0
while IFS= read -r f; do
  bash -n "$f" 2>/tmp/ea_sh_err || { echo "FAIL: $f"; cat /tmp/ea_sh_err; errs=$((errs+1)); }
done < <(find . -name "*.sh" \( "${PRUNE[@]}" \) -prune -o -name "*.sh" -print)
[ "$errs" -eq 0 ] && echo "OK" || fail_total=$((fail_total+errs))

# ── 3. Python: syntax (py_compile, does not run the module) ──────────────────
section "[3/5] Python syntax"
errs=0
while IFS= read -r f; do
  python3 -m py_compile "$f" 2>/tmp/ea_py_err || { echo "FAIL: $f"; cat /tmp/ea_py_err; errs=$((errs+1)); }
done < <(find . -name "*.py" \( "${PRUNE[@]}" \) -prune -o -name "*.py" -print)
[ "$errs" -eq 0 ] && echo "OK" || fail_total=$((fail_total+errs))

# ── 4. Skills: SKILL.md + evals ─────────────────
section "[4/5] Skills compliance"
errs=0
if [ -d skills ]; then
  while IFS= read -r skill_dir; do
    name=$(basename "$skill_dir")
    skill_md="$skill_dir/SKILL.md"
    evals="$skill_dir/evals/evals.json"
    if [ ! -f "$skill_md" ]; then
      echo "FAIL: $name — missing SKILL.md"; errs=$((errs+1)); continue
    fi
    grep -qE "^name:" "$skill_md"        || { echo "FAIL: $name — SKILL.md has no 'name:' in its frontmatter"; errs=$((errs+1)); }
    grep -qE "^description:" "$skill_md"  || { echo "FAIL: $name — SKILL.md has no 'description:' in its frontmatter"; errs=$((errs+1)); }
    if [ ! -f "$evals" ]; then
      echo "FAIL: $name — missing evals/evals.json"; errs=$((errs+1))
    else
      if ! python3 -c "import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if isinstance(d.get('evals'),list) and d['evals'] else 1)" "$evals" 2>/dev/null; then
        echo "FAIL: $name — evals.json is invalid or has an empty 'evals' array"; errs=$((errs+1))
      fi
      grep -q '{{' "$evals" && { echo "FAIL: $name — evals.json has unresolved templates {{...}}"; errs=$((errs+1)); }
    fi
  done < <(find skills -mindepth 1 -maxdepth 1 -type d | sort)
  [ "$errs" -eq 0 ] && echo "OK" || fail_total=$((fail_total+errs))
else
  echo "SKIP (no skills/ folder)"
fi

# ── 5. Scripts: shebang in scripts/*.py ────────────────────────────
section "[5/5] Shebang in top-level scripts"
errs=0
if [ -d scripts ]; then
  while IFS= read -r f; do
    head -n1 "$f" | grep -qE "^#!" || { echo "FAIL: $f — no shebang (#!/usr/bin/env python3)"; errs=$((errs+1)); }
  done < <(find scripts -maxdepth 1 -name "*.py" 2>/dev/null)
  [ "$errs" -eq 0 ] && echo "OK" || fail_total=$((fail_total+errs))
else
  echo "SKIP (no scripts/ folder)"
fi

# ── Summary ─────────────────────────────────────────────────────────────────
echo ""
if [ "$fail_total" -eq 0 ]; then
  echo "✅ Repository audit: ALL OK"
  exit 0
else
  echo "❌ Repository audit: $fail_total failure(s)"
  exit 1
fi
