#!/usr/bin/env python3
"""Render .itermcolors presets from a theme JSON, and report contrast.

    python3 tools/make_iterm_theme.py palettes/lexbrief.tokens.json

Writes each preset named in the JSON to dist/iterm2/<file>, using the
26 color keys iTerm2 expects. Contrast is printed against each preset's own
background; the LOW lines are conventional ANSI slots (black on dark, white on
light) and are reported rather than hidden.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

COLOR_KEYS = ["Background Color", "Foreground Color", "Bold Color", "Cursor Color",
              "Cursor Text Color", "Selection Color", "Selected Text Color",
              "Link Color", "Badge Color", "Cursor Guide Color"]


def components(hex_value, alpha):
    h = hex_value.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return alpha, r, g, b


def block(hex_value, alpha):
    a, r, g, b = components(hex_value, alpha)
    return (
        "\t<dict>\n"
        f"\t\t<key>Alpha Component</key>\n\t\t<real>{a}</real>\n"
        f"\t\t<key>Blue Component</key>\n\t\t<real>{b}</real>\n"
        "\t\t<key>Color Space</key>\n\t\t<string>sRGB</string>\n"
        f"\t\t<key>Green Component</key>\n\t\t<real>{g}</real>\n"
        f"\t\t<key>Red Component</key>\n\t\t<real>{r}</real>\n"
        "\t</dict>\n"
    )


def render(preset):
    entries = {}
    for slot, (hex_value, _role) in preset["ansi"].items():
        entries[f"Ansi {slot} Color"] = (hex_value, 1.0)
    entries["Background Color"] = (preset["background"], 1.0)
    entries["Foreground Color"] = (preset["foreground"], 1.0)
    entries["Bold Color"] = (preset["bold"], 1.0)
    entries["Cursor Color"] = (preset["cursor"], 1.0)
    entries["Cursor Text Color"] = (preset["cursor_text"], 1.0)
    entries["Selection Color"] = (preset["selection"], 1.0)
    entries["Selected Text Color"] = (preset["selected_text"], 1.0)
    entries["Link Color"] = (preset["link"], 1.0)
    entries["Badge Color"] = tuple(preset["badge"])
    entries["Cursor Guide Color"] = tuple(preset["cursor_guide"])

    missing = [k for k in COLOR_KEYS + [f"Ansi {i} Color" for i in range(16)] if k not in entries]
    assert not missing, f"missing color keys: {missing}"

    out = ['<?xml version="1.0" encoding="UTF-8"?>\n',
           '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
           '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n',
           '<plist version="1.0">\n', '<dict>\n']
    for key in sorted(entries):
        hex_value, alpha = entries[key]
        out.append(f"\t<key>{key}</key>\n" + block(hex_value, alpha))
    out += ["</dict>\n", "</plist>\n"]
    return "".join(out)


def lum(hex_value):
    def channel(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    h = hex_value.lstrip("#")
    r, g, b = (channel(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def from_catalog(preset):
    """catalog.json holds the exact terminal values for the families built from it."""
    c = preset["colors"]
    key = lambda k: c[k]["hex"]
    return {
        "file": Path(preset["download"]).name,
        "label": preset["name"],
        "background": key("Background Color"),
        "foreground": key("Foreground Color"),
        "bold": key("Bold Color"),
        "cursor": key("Cursor Color"),
        "cursor_text": key("Cursor Text Color"),
        "selection": key("Selection Color"),
        "selected_text": key("Selected Text Color"),
        "link": key("Link Color"),
        "badge": [c["Badge Color"]["hex"], c["Badge Color"]["alpha"]],
        "cursor_guide": [c["Cursor Guide Color"]["hex"], c["Cursor Guide Color"]["alpha"]],
        "ansi": {str(i): [key(f"Ansi {i} Color"),
                          next((a["name"] for a in preset.get("ansi", []) if a["index"] == i), "")]
                 for i in range(16)},
    }


def main(path):
    data = json.loads(Path(path).read_text())
    if "terminal" not in data:
        for preset in data["presets"]:
            write(from_catalog(preset))
        return
    for mode, preset in data["terminal"].items():
        write(preset)


def write(preset):
    out = ROOT / "dist" / "iterm2" / preset["file"]
    out.write_text(render(preset))
    bg = preset["background"]
    print(f"{preset['label']}: {out.name} ({out.stat().st_size} bytes)")
    print(f"  text/background {ratio(preset['foreground'], bg):.2f}:1")
    for slot in sorted(preset["ansi"], key=int):
        hex_value, role = preset["ansi"][slot]
        r = ratio(hex_value, bg)
        note = "" if r >= 4.5 else ("  <-- 3:1 only" if r >= 3 else "  <-- LOW")
        print(f"  ansi {int(slot):2} {hex_value} {r:5.2f}{note}  {role}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "palettes/lexbrief.tokens.json"))