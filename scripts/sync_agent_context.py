#!/usr/bin/env python3
"""Generate the per-tool context files from AGENTS.md, the only editable source.

Usage:
    python3 scripts/sync_agent_context.py           # write CLAUDE.md and GEMINI.md
    python3 scripts/sync_agent_context.py --check    # exit 1 if they are out of sync
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "AGENTS.md")

# File name -> tool that reads it
TARGETS = {
    "CLAUDE.md": "Claude Code",
    "GEMINI.md": "Gemini / Antigravity",
}

BANNER = (
    "<!-- GENERATED from AGENTS.md — DO NOT EDIT BY HAND.\n"
    "     Edit AGENTS.md and run: python3 scripts/sync_agent_context.py -->\n\n"
)


def render(source_text):
    return BANNER + source_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that the generated files are in sync; writes nothing.",
    )
    args = parser.parse_args()

    if not os.path.isfile(SOURCE):
        print(f"ERROR: {SOURCE} not found", file=sys.stderr)
        return 2

    with open(SOURCE, encoding="utf-8") as f:
        expected = render(f.read())

    drift = []
    for filename in TARGETS:
        path = os.path.join(ROOT, filename)
        if args.check:
            current = ""
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as f:
                    current = f.read()
            if current != expected:
                drift.append(filename)
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(expected)
            print(f"  generated: {filename}")

    if args.check:
        if drift:
            print(
                "ERROR: these files are out of sync with AGENTS.md: "
                + ", ".join(drift)
                + "\n  Run: python3 scripts/sync_agent_context.py",
                file=sys.stderr,
            )
            return 1
        print("✅ Agent context in sync with AGENTS.md")
        return 0

    print("✅ Context files generated from AGENTS.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
