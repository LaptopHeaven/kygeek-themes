#!/usr/bin/env python3
"""Render VS Code, Windows Terminal and GNOME Terminal files for every palette.

    python3 tools/make_app_presets.py

Reads the same sources the themes page reads: catalog.json for Heritage and
Gibson '95, lexbrief.tokens.json for LexBrief. Writes:

    dist/vscode/<family>.vsix              one extension, every variant
    dist/windows-terminal/<family>.json    "schemes" root key, paste-ready
    dist/ubuntu/install-<family>.sh        adds the profiles to GNOME Terminal

The ANSI values are taken verbatim, so all four app formats agree with the
iTerm2 presets by construction.
"""
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "palettes"
OUT = ROOT / "dist"

catalog = json.loads((DATA / "catalog.json").read_text())
lexbrief = json.loads((DATA / "lexbrief.tokens.json").read_text())
deadpool = json.loads((DATA / "deadpool.tokens.json").read_text())
wildcat = json.loads((DATA / "wildcat.tokens.json").read_text())
bloodhorse = json.loads((DATA / "bloodhorse.tokens.json").read_text())
troposphere = json.loads((DATA / "troposphere.tokens.json").read_text())
anodized = json.loads((DATA / "anodized.tokens.json").read_text())
tinderbox = json.loads((DATA / "tinderbox.tokens.json").read_text())
aviary = json.loads((DATA / "aviary.tokens.json").read_text())
fairground = json.loads((DATA / "fairground.tokens.json").read_text())
presets = {p["id"]: p for p in catalog["presets"]}

ANSI_NAMES = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White",
              "Bright Black", "Bright Red", "Bright Green", "Bright Yellow",
              "Bright Blue", "Bright Magenta", "Bright Cyan", "Bright White"]


def from_iterm(preset_id):
    colors = presets[preset_id]["colors"]
    return {
        "bg": colors["Background Color"]["hex"],
        "fg": colors["Foreground Color"]["hex"],
        "cursor": colors["Cursor Color"]["hex"],
        "selection": colors["Selection Color"]["hex"],
        "ansi": [colors[f"Ansi {i} Color"]["hex"] for i in range(16)],
    }


def from_tokens(data, mode="dark"):
    t = data["terminal"][mode]
    return {
        "bg": t["background"],
        "fg": t["foreground"],
        "cursor": t["cursor"],
        "selection": t["selection"],
        "ansi": [t["ansi"][str(i)][0] for i in range(16)],
    }


# (family, family name, one-line description, [(variant id, label, appearance, palette)])
FAMILIES = [
    ("heritage", "Heritage",
     "Warm neutrals, muted accents, cream and olive instead of white and black.",
     [("heritage-light", "Heritage Light", "light", from_iterm("heritage-light")),
      ("heritage-dark", "Heritage Dark", "dark", from_iterm("heritage-dark"))]),
    ("gibson-95", "Gibson '95",
     "Neon cyberpunk terminal theme inspired by Hackers (1995).",
     [("gibson-95", "Gibson '95", "dark", from_iterm("gibson-95"))]),
    ("lexbrief", "LexBrief",
     "Paper, ink and Kentucky green: the Lexington Brief house tokens.",
     [("lexbrief-light", "LexBrief Light", "light", from_tokens(lexbrief, "light")),
      ("lexbrief-dark", "LexBrief Dark", "dark", from_tokens(lexbrief, "dark"))]),
    ("deadpool", "Deadpool",
     "Red suit, cold light: a dark theme from the films' blue-charcoal grade.",
     [("deadpool-dark", "Deadpool Dark", "dark", from_tokens(deadpool))]),
    ("wildcat", "Wildcat",
     "The University of Kentucky brand palette, light and dark.",
     [("wildcat-light", "Wildcat Light", "light", from_tokens(wildcat, "light")),
      ("wildcat-dark", "Wildcat Dark", "dark", from_tokens(wildcat, "dark"))]),
    ("bloodhorse", "BloodHorse",
     "The BloodHorse stylesheets as a light and dark theme.",
     [("bloodhorse-light", "BloodHorse Light", "light", from_tokens(bloodhorse, "light")),
      ("bloodhorse-dark", "BloodHorse Dark", "dark", from_tokens(bloodhorse, "dark"))]),
    ("troposphere", "Troposphere",
     "Navy ground, aqua light, one loud pink: a 2027 fashion palette.",
     [("troposphere-light", "Troposphere Light", "light", from_tokens(troposphere, "light")),
      ("troposphere-dark", "Troposphere Dark", "dark", from_tokens(troposphere, "dark"))]),
    ("anodized", "Anodized",
     "Metallic shimmers on a graphite ground: turquoise, cobalt, gold flake.",
     [("anodized-light", "Anodized Light", "light", from_tokens(anodized, "light")),
      ("anodized-dark", "Anodized Dark", "dark", from_tokens(anodized, "dark"))]),
    ("tinderbox", "Tinderbox",
     "Tiger's eye, spice route and Tibetan red, with one cool breath of aqua.",
     [("tinderbox-light", "Tinderbox Light", "light", from_tokens(tinderbox, "light")),
      ("tinderbox-dark", "Tinderbox Dark", "dark", from_tokens(tinderbox, "dark"))]),
    ("aviary", "Aviary",
     "Macaw green, coral reef and sulphur spring on paper.",
     [("aviary-light", "Aviary Light", "light", from_tokens(aviary, "light")),
      ("aviary-dark", "Aviary Dark", "dark", from_tokens(aviary, "dark"))]),
    ("fairground", "Fairground",
     "Summer sun, racing red and a night-blue edge.",
     [("fairground-light", "Fairground Light", "light", from_tokens(fairground, "light")),
      ("fairground-dark", "Fairground Dark", "dark", from_tokens(fairground, "dark"))]),
]

# --- VS Code ----------------------------------------------------------------

def rgb(hex_value):
    h = hex_value.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexof(r, g, b):
    return "#%02X%02X%02X" % (max(0, min(255, round(r))),
                              max(0, min(255, round(g))),
                              max(0, min(255, round(b))))


def mix(a, b, t):
    return hexof(*(x + (y - x) * t for x, y in zip(rgb(a), rgb(b))))


def vscode_theme(variant_id, label, appearance, p):
    bg, fg, sel, cur, a = p["bg"], p["fg"], p["selection"], p["cursor"], p["ansi"]
    quiet = mix(bg, fg, 0.05)
    rail = mix(bg, fg, 0.09)
    colors = {
        "editor.background": bg,
        "editor.foreground": fg,
        "editor.selectionBackground": sel,
        "editor.selectionForeground": fg,
        "editor.lineHighlightBackground": quiet,
        "editorCursor.foreground": cur,
        "editorLineNumber.foreground": a[8],
        "editorWhitespace.foreground": mix(bg, fg, 0.16),
        "editorWidget.background": rail,
        "editorWidget.border": a[8],
        "sideBar.background": quiet,
        "sideBar.foreground": a[8],
        "sideBarSectionHeader.background": rail,
        "activityBar.background": rail,
        "activityBar.foreground": fg,
        "activityBar.inactiveForeground": a[8],
        "titleBar.activeBackground": rail,
        "titleBar.activeForeground": fg,
        "titleBar.inactiveBackground": rail,
        "statusBar.background": rail,
        "statusBar.foreground": fg,
        "statusBar.noFolderBackground": rail,
        "tab.activeBackground": bg,
        "tab.activeForeground": fg,
        "tab.inactiveBackground": quiet,
        "tab.inactiveForeground": a[8],
        "tab.border": rail,
        "panel.background": quiet,
        "panelTitle.activeForeground": fg,
        "list.hoverBackground": rail,
        "list.activeSelectionBackground": sel,
        "list.activeSelectionForeground": fg,
        "focusBorder": cur,
        "terminal.background": bg,
        "terminal.foreground": fg,
        "terminalCursor.foreground": cur,
        "terminal.selectionBackground": sel,
    }
    names = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White",
             "BrightBlack", "BrightRed", "BrightGreen", "BrightYellow",
             "BrightBlue", "BrightMagenta", "BrightCyan", "BrightWhite"]
    for name, value in zip(names, a):
        colors[f"terminal.ansi{name}"] = value
    tokens = [
        (["comment", "punctuation.definition.comment"], a[8], "italic"),
        (["string", "constant.other.symbol"], a[2], None),
        (["constant.numeric", "constant.language"], a[3], None),
        (["keyword", "storage", "keyword.control"], a[5], None),
        (["entity.name.function", "support.function", "entity.name.type"], a[4], None),
        (["variable", "variable.other", "meta.object-literal.key"], a[6], None),
        (["keyword.operator", "punctuation"], fg, None),
    ]
    return {
        "name": f"{label}",
        "type": appearance,
        "colors": colors,
        "tokenColors": [{"scope": s, "settings": {"foreground": c, **({"fontStyle": st} if st else {})}}
                        for s, c, st in tokens],
    }


VSIX_MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="{id}" Version="{version}" Publisher="{publisher}" />
    <DisplayName>{display}</DisplayName>
    <Description xml:space="preserve">{description}</Description>
    <Tags>theme,color-theme,kygeek</Tags>
    <Categories>Themes</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.70.0" />
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code" />
  </Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
  </Assets>
</PackageManifest>
"""

CONTENT_TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/octet-stream" />
  <Default Extension="vsixmanifest" ContentType="text/xml" />
</Types>
"""


def build_vsix(family, display, description, variants, target):
    publisher, name = "kygeek", f"{family}-theme"
    themes = []
    files = {}
    for variant_id, label, appearance, p in variants:
        path = f"themes/{variant_id}.json"
        files[f"extension/{path}"] = json.dumps(vscode_theme(variant_id, label, appearance, p), indent=2)
        themes.append({"label": label, "uiTheme": "vs" if appearance == "light" else "vs-dark",
                       "path": f"./{path}"})
    package = {
        "name": name,
        "displayName": display,
        "description": description,
        "version": versions_for(family),
        "publisher": publisher,
        "license": "MIT",
        "engines": {"vscode": "^1.70.0"},
        "categories": ["Themes"],
        "contributes": {"themes": themes},
    }
    manifest = VSIX_MANIFEST.format(
        id=f"{publisher}.{name}", version=package["version"], publisher=publisher,
        display=display, description=description)
    def add(name, body):
        # fixed mtime: a rebuild should not churn the binary in git
        info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, body)

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        add("[Content_Types].xml", CONTENT_TYPES)
        add("extension.vsixmanifest", manifest)
        add("extension/package.json", json.dumps(package, indent=2))
        for path, body in files.items():
            add(path, body)
    return target


def versions_for(family):
    family_row = {f["id"]: f for f in catalog["families"]}.get(family)
    return family_row["version"] if family_row else lexbrief["version"]


# --- Windows Terminal -------------------------------------------------------

def build_windows_terminal(family, variants, target):
    schemes = []
    for _, label, _, p in variants:
        a = p["ansi"]
        schemes.append({
            "name": label,
            "background": p["bg"],
            "foreground": p["fg"],
            "cursorColor": p["cursor"],
            "selectionBackground": p["selection"],
            "black": a[0], "red": a[1], "green": a[2], "yellow": a[3],
            "blue": a[4], "purple": a[5], "cyan": a[6], "white": a[7],
            "brightBlack": a[8], "brightRed": a[9], "brightGreen": a[10],
            "brightYellow": a[11], "brightBlue": a[12], "brightPurple": a[13],
            "brightCyan": a[14], "brightWhite": a[15],
        })
    target.write_text(json.dumps({"schemes": schemes}, indent=2) + "\n")
    return target


# --- GNOME Terminal (Ubuntu) ------------------------------------------------

UBUNTU_TEMPLATE = """#!/usr/bin/env bash
# {display} for GNOME Terminal on Ubuntu. Generated by tools/make_app_presets.py.
# Adds (or updates) one profile per variant and leaves your existing profiles alone.
#   bash {filename}
set -euo pipefail
base="/org/gnome/terminal/legacy/profiles:"

write_profile() {{
  uuid="$1"; name="$2"; bg="$3"; fg="$4"; cursor="$5"; palette="$6"
  dconf write "$base/:/$uuid/visible-name" "'$name'"
  dconf write "$base/:/$uuid/use-theme-colors" "false"
  dconf write "$base/:/$uuid/background-color" "'$bg'"
  dconf write "$base/:/$uuid/foreground-color" "'$fg'"
  dconf write "$base/:/$uuid/bold-color-same-as-fg" "true"
  dconf write "$base/:/$uuid/cursor-colors-set" "true"
  dconf write "$base/:/$uuid/cursor-background-color" "'$cursor'"
  dconf write "$base/:/$uuid/cursor-foreground-color" "'$bg'"
  dconf write "$base/:/$uuid/palette" "$palette"

  list=$(dconf read "$base/list" 2>/dev/null || true)
  case "$list" in
    ""|"@as []") list="['$uuid']" ;;
    *"'$uuid'"*) ;;
    *) list="${{list%]}}, '$uuid']" ;;
  esac
  dconf write "$base/list" "$list"
}}

{installs}
echo "Done. Pick the profile in Terminal > Preferences > Profiles."
"""


def gnome_rgb(hex_value):
    return "rgb(%d,%d,%d)" % rgb(hex_value)


def shq(text):
    # single-quoted for bash; an embedded quote would otherwise end the string
    return "'" + text.replace("'", "'\\''") + "'"


def build_ubuntu(family, display, variants, target):
    installs = []
    for variant_id, label, _, p in variants:
        palette = "[" + ", ".join(f"'{gnome_rgb(c)}'" for c in p["ansi"]) + "]"
        installs.append(
            f"# {label}\n"
            f"write_profile {shq('kygeek-' + variant_id)} {shq(label)} "
            f"{shq(gnome_rgb(p['bg']))} {shq(gnome_rgb(p['fg']))} "
            f"{shq(gnome_rgb(p['cursor']))} \\\n  {shq(palette)}"
        )
    target.write_text(UBUNTU_TEMPLATE.format(display=display, filename=target.name,
                                             installs="\n\n".join(installs)))
    target.chmod(0o755)
    return target


def main():
    (OUT / "vscode").mkdir(parents=True, exist_ok=True)
    (OUT / "windows-terminal").mkdir(parents=True, exist_ok=True)
    (OUT / "ubuntu").mkdir(parents=True, exist_ok=True)
    for family, display, description, variants in FAMILIES:
        vsix = build_vsix(family, display, description, variants, OUT / "vscode" / f"{family}.vsix")
        wt = build_windows_terminal(family, variants, OUT / "windows-terminal" / f"{family}.json")
        sh = build_ubuntu(family, display, variants, OUT / "ubuntu" / f"install-{family}.sh")
        print(f"{display}: {vsix.name} {vsix.stat().st_size}B, {wt.name}, {sh.name}")


if __name__ == "__main__":
    main()
