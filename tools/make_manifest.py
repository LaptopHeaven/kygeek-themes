#!/usr/bin/env python3
"""Write manifest.json for every palette and app file in dist/.

    python3 tools/make_manifest.py

The manifest is what the website and any installer reads: family -> variant ->
app -> file, with size and sha256. It fails rather than describing a file that
does not exist, so a half-built palette cannot be published.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PALETTES = ROOT / "palettes"

sys.path.insert(0, str(ROOT / "tools"))
from make_agent_presets import claude_slug  # noqa: E402
from make_app_presets import FAMILIES  # noqa: E402

CATALOG = json.loads((PALETTES / "catalog.json").read_text())
CATALOG_PRESETS = {p["id"]: p for p in CATALOG["presets"]}
FAMILY_ROWS = {f["id"]: f for f in CATALOG["families"]}


def iterm_name(family, variant_id, appearance):
    """Catalog families carry their preset filename; token-file families carry it per mode."""
    if variant_id in CATALOG_PRESETS:
        return Path(CATALOG_PRESETS[variant_id]["download"]).name
    tokens = json.loads((PALETTES / f"{family}.tokens.json").read_text())
    return tokens["terminal"][appearance]["file"]


def entry(path, app):
    full = ROOT / path
    assert full.is_file(), f"missing {path}"
    body = full.read_bytes()
    return {"app": app, "path": path, "asset": Path(path).name,
            "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def main():
    families = []
    for family, display, _description, variants in FAMILIES:
        version = FAMILY_ROWS.get(family, {}).get("version", "")
        if not version:  # LexBrief lives only as a token file, not a catalog family
            version = json.loads((PALETTES / f"{family}.tokens.json").read_text()).get("version", "")
        out = {"id": family, "name": display, "version": version, "variants": []}
        for variant_id, label, appearance, _palette in variants:
            files = [
                entry(f"dist/iterm2/{iterm_name(family, variant_id, appearance)}", "iterm2"),
                entry(f"dist/vscode/{family}.vsix", "vscode"),
                entry(f"dist/windows-terminal/{family}.json", "windows-terminal"),
                entry(f"dist/ubuntu/install-{family}.sh", "ubuntu"),
                entry(f"dist/claude/{claude_slug(variant_id, appearance)}.json", "claude"),
                entry(f"dist/opencode/kygeek-{family}.json", "opencode"),
            ]
            out["variants"].append({"id": variant_id, "label": label,
                                    "appearance": appearance, "files": files})
        families.append(out)
    manifest = {
        "schemaVersion": 1,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "apps": ["iterm2", "vscode", "windows-terminal", "ubuntu", "claude", "opencode"],
        "families": families,
    }
    path = ROOT / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    total = sum(len(v["files"]) for f in families for v in f["variants"])
    print(f"wrote {path.name}: {len(families)} families, "
          f"{sum(len(f['variants']) for f in families)} variants, {total} file records")


if __name__ == "__main__":
    main()
