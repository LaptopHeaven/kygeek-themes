#!/usr/bin/env python3
"""Rebuild everything in dist/ and refresh manifest.json.

    python3 tools/build.py

Order matters: iTerm2 presets first (catalog + token files), then the three
per-app generators, then the manifest that indexes them.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = ["lexbrief", "deadpool", "wildcat", "bloodhorse", "troposphere",
          "anodized", "tinderbox", "aviary", "fairground"]


def run(*args):
    print("$", " ".join(str(a) for a in args))
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


def main():
    run("tools/make_iterm_theme.py", "palettes/catalog.json")
    for name in TOKENS:
        run("tools/make_iterm_theme.py", f"palettes/{name}.tokens.json")
    run("tools/make_app_presets.py")
    run("tools/make_ghostty_theme.py")
    run("tools/make_agent_presets.py")
    run("tools/make_manifest.py")


if __name__ == "__main__":
    main()
