#!/usr/bin/env python3
"""Render Ghostty theme files for every catalog palette variant.

    python3 tools/make_ghostty_theme.py

Ghostty reads theme files from ~/.config/ghostty/themes/<name>, so:

    cp dist/ghostty/* ~/.config/ghostty/themes/
    # ~/.config/ghostty/config
    theme = light:heritage-light,dark:heritage-dark

Colors come from palettes/catalog.json via from_iterm(), the same source the
VS Code, Windows Terminal and GNOME Terminal files use, so nothing drifts.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "ghostty"

sys.path.insert(0, str(ROOT / "tools"))
from make_app_presets import FAMILIES  # noqa: E402


def render(pal):
    lines = [
        f"background = {pal['bg']}",
        f"foreground = {pal['fg']}",
        f"cursor-color = {pal['cursor']}",
        f"cursor-text = {pal['bg']}",
        f"selection-background = {pal['selection']}",
        f"selection-foreground = {pal['fg']}",
        "",
    ]
    lines += [f"palette = {i}={c}" for i, c in enumerate(pal["ansi"])]
    return "\n".join(lines) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for _family, _label, _desc, variants in FAMILIES:
        for vid, _vlabel, _appearance, palette in variants:
            (OUT / vid).write_text(render(palette))
            print("wrote", (OUT / vid).relative_to(ROOT))


if __name__ == "__main__":
    main()
