#!/usr/bin/env python3
"""Render Claude Code and OpenCode theme files for every palette.

    python3 tools/make_agent_presets.py

Both CLIs read theme JSON from their own config dir:

    ~/.claude/themes/<slug>.json           one file per variant, {name, base, overrides}
    ~/.config/opencode/themes/<name>.json   one file per family, mode trees

Colors come from the same sources as the other app files (tools/make_app_presets.py
for ANSI, palettes/*.tokens.json for the semantic roles), so nothing drifts.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "palettes"
OUT = ROOT / "dist"

sys.path.insert(0, str(ROOT / "tools"))
from make_app_presets import FAMILIES, from_iterm, from_tokens  # noqa: E402

TOKENS = {
    "heritage": json.loads((DATA / "heritage.tokens.json").read_text()),
    "lexbrief": json.loads((DATA / "lexbrief.tokens.json").read_text()),
    "deadpool": json.loads((DATA / "deadpool.tokens.json").read_text()),
    "wildcat": json.loads((DATA / "wildcat.tokens.json").read_text()),
    "bloodhorse": json.loads((DATA / "bloodhorse.tokens.json").read_text()),
}

# OpenCode needs a base hue for its alias map; closest of the eight it understands.
HUE = {"heritage": "green", "gibson-95": "cyan", "lexbrief": "green",
       "deadpool": "red", "wildcat": "blue", "bloodhorse": "purple",
       "troposphere": "magenta",
       "anodized": "blue", "tinderbox": "yellow", "aviary": "green",
       "fairground": "red"}


def claude_slug(variant_id, appearance):
    """gibson-95 is dark-only and carries no mode in its id; make every filename predictable."""
    return variant_id if variant_id.endswith(appearance) else f"{variant_id}-{appearance}"


def rgb(hex_value):
    h = hex_value.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexof(r, g, b):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def mix(a, b, t):
    return hexof(*(x + (y - x) * t for x, y in zip(rgb(a), rgb(b))))


def semantic(family, mode, palette):
    """Common role names for every family; falls back to ANSI where no token set exists."""
    a = palette["ansi"]
    if family in TOKENS:
        data = TOKENS[family]
        t = (data.get("tokens") or data["themes"])[mode]
        if family == "lexbrief":
            return {
                "bg": t["paper"], "surface": t["paper-raised"], "raised": t["paper-raised"],
                "fg": t["ink"], "muted": t["muted"], "primary": t["brand"],
                "on_primary": t["on-brand"], "accent": t["accent"], "border": t["line"],
                "control": t["line-strong"], "focus": t["deep"], "success": t["brand"],
                "warning": t["accent"], "error": t["alert"], "selection": t["line"],
            }
        # terminal-only families (Deadpool) carry no feedback roles; fall back to ANSI
        return {
            "bg": t["background"], "surface": t["surface"], "raised": t["surface-raised"],
            "fg": t["foreground"], "muted": t["muted"], "primary": t["primary"],
            "on_primary": t["on-primary"], "accent": t["accent"], "border": t["border"],
            "control": t["control-border"], "focus": t["focus"],
            "success": t.get("success", a[2]), "warning": t.get("warning", a[3]),
            "error": t.get("error", a[1]), "selection": t["selection"],
        }
    return {
        "bg": palette["bg"], "surface": mix(palette["bg"], palette["fg"], 0.06),
        "raised": mix(palette["bg"], palette["fg"], 0.10), "fg": palette["fg"],
        "muted": a[8], "primary": a[4], "on_primary": palette["bg"], "accent": a[6],
        "border": a[8], "control": a[8], "focus": a[6], "success": a[2],
        "warning": a[3], "error": a[1], "selection": palette["selection"],
    }


# --- Claude Code -------------------------------------------------------------

SUBAGENTS = {"red": 1, "green": 2, "yellow": 3, "blue": 4, "purple": 5, "orange": 11,
             "pink": 13, "cyan": 6}


def claude_theme(family, label, appearance, palette):
    s = semantic(family, appearance, palette)
    bg, fg, a = s["bg"], s["fg"], palette["ansi"]
    overrides = {
        "claude": s["primary"],
        "claudeShimmer": mix(s["primary"], fg, 0.30),
        "text": fg,
        "inverseText": s["on_primary"],
        "inactive": s["muted"],
        "inactiveShimmer": mix(s["muted"], fg, 0.30),
        "subtle": s["control"],
        "suggestion": s["accent"],
        "permission": s["accent"],
        "permissionShimmer": mix(s["accent"], bg, 0.30),
        "remember": s["accent"],
        "success": s["success"],
        "error": s["error"],
        "warning": s["warning"],
        "warningShimmer": mix(s["warning"], bg, 0.30),
        "merged": s["primary"],
        "promptBorder": s["control"],
        "promptBorderShimmer": mix(s["control"], bg, 0.30),
        "planMode": s["focus"],
        "autoAccept": s["accent"],
        "bashBorder": s["warning"],
        "ide": s["primary"],
        "fastMode": s["accent"],
        "fastModeShimmer": mix(s["accent"], bg, 0.30),
        "effortUltra": s["focus"],
        "diffAdded": mix(bg, s["success"], 0.22),
        "diffRemoved": mix(bg, s["error"], 0.22),
        "diffAddedDimmed": mix(bg, s["success"], 0.10),
        "diffRemovedDimmed": mix(bg, s["error"], 0.10),
        "diffAddedWord": mix(bg, s["success"], 0.42),
        "diffRemovedWord": mix(bg, s["error"], 0.42),
        "userMessageBackground": s["surface"],
        "userMessageBackgroundHover": s["raised"],
        "bashMessageBackgroundColor": s["surface"],
        "memoryBackgroundColor": s["raised"],
        "selectionBg": s["selection"],
        "composerSidebarBackground": s["surface"],
        "rate_limit_fill": s["primary"],
        "rate_limit_empty": s["border"],
        "briefLabelYou": s["muted"],
        "briefLabelClaude": s["primary"],
    }
    for name, slot in SUBAGENTS.items():
        overrides[f"{name}_FOR_SUBAGENTS_ONLY"] = a[slot]
    return {"name": label, "base": appearance, "overrides": overrides}


# --- OpenCode ----------------------------------------------------------------

def oc_tree(family, mode, palette):
    s = semantic(family, mode, palette)
    a = palette["ansi"]
    bg, fg = s["bg"], s["fg"]
    return {
        "text": {
            "base": fg,
            "muted": s["muted"],
            "faint": mix(fg, bg, 0.45),
            "selection": s["on_primary"],
            "action": {
                "primary": {"base": s["primary"], "$hovered": mix(s["primary"], fg, 0.25),
                            "$disabled": s["muted"]},
                "secondary": {"base": s["accent"], "$hovered": mix(s["accent"], fg, 0.25)},
                "destructive": {"base": s["error"], "$hovered": mix(s["error"], fg, 0.25)},
            },
            "formfield": {"base": fg, "placeholder": s["muted"]},
        },
        "background": {
            "base": bg,
            "selection": s["selection"],
            "raised": {"base": s["surface"], "high": s["raised"],
                       "max": mix(s["raised"], fg, 0.06)},
            "action": {"primary": {"base": s["primary"], "$hovered": mix(s["primary"], fg, 0.25)},
                       "destructive": {"base": s["error"]}},
            "formfield": {"base": s["surface"]},
        },
        "border": {"base": s["border"], "active": s["focus"], "subtle": mix(s["border"], bg, 0.4)},
        "scrollbar": {"base": s["control"]},
        "diff": {
            "text": {"added": s["success"], "removed": s["error"], "context": s["muted"]},
            "background": {"added": mix(bg, s["success"], 0.18),
                           "removed": mix(bg, s["error"], 0.18),
                           "context": s["surface"]},
            "highlight": {"added": mix(bg, s["success"], 0.38),
                          "removed": mix(bg, s["error"], 0.38)},
            "lineNumber": {"text": s["muted"],
                           "background": {"added": mix(bg, s["success"], 0.10),
                                          "removed": mix(bg, s["error"], 0.10)}},
            "hunkHeader": s["accent"],
        },
        "syntax": {
            "comment": s["muted"], "keyword": a[5], "function": a[2], "variable": a[6],
            "string": a[3], "number": a[11], "type": a[4], "operator": a[4],
            "punctuation": s["muted"],
        },
        "markdown": {
            "text": fg, "heading": s["primary"], "link": s["primary"],
            "linkText": s["accent"], "code": s["accent"], "blockQuote": s["muted"],
            "emphasis": s["accent"], "strong": s["primary"], "horizontalRule": s["border"],
            "listItem": s["primary"], "listEnumeration": s["accent"], "image": s["accent"],
            "imageText": fg, "codeBlock": mix(bg, fg, 0.07),
        },
        "hue": {alias: f"$hue.{name}" for alias, name in
                (("accent", HUE[family]), ("interactive", HUE[family]), ("neutral", "gray"))},
        "categorical": ["accent", "green", "purple"],
    }


def opencode_theme(family, variants):
    # opencode 2.4.2 accepts mode trees only; a "base" key is rejected as invalid.
    return {"$schema": "https://opencode.ai/theme.json",
            **{appearance: oc_tree(family, appearance, palette)
               for _, _, appearance, palette in variants}}


def main():
    for sub in ("claude", "opencode"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    made = 0
    for family, display, _, variants in FAMILIES:
        for variant_id, label, appearance, palette in variants:
            path = OUT / "claude" / f"{claude_slug(variant_id, appearance)}.json"
            path.write_text(json.dumps(claude_theme(family, label, appearance, palette), indent=2) + "\n")
            made += 1
        oc = OUT / "opencode" / f"kygeek-{family}.json"
        oc.write_text(json.dumps(opencode_theme(family, variants), indent=2) + "\n")
        made += 1
        print(f"{display}: claude {len(variants)} file(s), opencode {oc.name} "
              f"({oc.stat().st_size}B, modes {[v[2] for v in variants]})")
    print(f"{made} files")


if __name__ == "__main__":
    main()
