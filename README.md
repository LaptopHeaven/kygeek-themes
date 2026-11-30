# kygeek themes

Six color palettes, built as theme files for the tools I actually use. Each palette gets the same set of app files, generated from one token file so the colors cannot drift between them.

Everything in `dist/` is generated. Edit a palette in `palettes/`, run
`python3 tools/build.py`, and commit both.

## Palettes

| Palette | Variants | Character |
|---|---|---|
| Heritage | light, dark | Warm neutrals from the Benjamin Moore Color Trends 2027 chips; the default look for my documents |
| Gibson '95 | dark | Neon cyberpunk terminal, Hackers (1995), no daylight variant |
| LexBrief | light, dark | Paper, ink and Kentucky green: the Lexington Brief house tokens |
| Deadpool | dark | The films' blue-charcoal grade with one loud red |
| Wildcat | light, dark | The University of Kentucky brand palette, unofficial |
| BloodHorse | light, dark | The BloodHorse stylesheets: navy links, slate-green bars, gold rules |

## Apps

Every variant ships the same six files. A palette with one variant is dark-only by design, not half-built; `manifest.json` records exactly what exists.

| App | File | Install |
|---|---|---|
| iTerm2 | `dist/iterm2/<Palette>.itermcolors` | Settings → Profiles → Colors → Color Presets → Import |
| VS Code | `dist/vscode/<palette>.vsix` | `code --install-extension dist/vscode/heritage.vsix`, then Ctrl/Cmd+K Ctrl/Cmd+T |
| Windows Terminal | `dist/windows-terminal/<palette>.json` | paste the `schemes` object into `settings.json`, pick it under the profile's Appearance |
| Ubuntu (GNOME Terminal) | `dist/ubuntu/install-<palette>.sh` | `bash install-heritage.sh`; adds profiles via dconf, keeps existing ones |
| Claude Code | `dist/claude/<variant>.json` | copy to `~/.claude/themes/`, then `/theme` or `"theme": "custom:<slug>"` |
| OpenCode | `dist/opencode/kygeek-<palette>.json` | copy to `~/.config/opencode/themes/`, then Open settings → Theme |

`dist/heritage.css` is the web token sheet for the Heritage palette.

Every app file carries the same ANSI values as that palette's iTerm2 preset. The VS Code syntax colors and the Claude Code / OpenCode token mapping are those ANSI slots, not a separate design.

## Layout

```
palettes/     token files, one per palette, plus catalog.json (exact iTerm2 values)
tools/        the generators; build.py runs them in order
dist/         generated app files, committed so downloads work without a build
manifest.json family -> variant -> app -> path, bytes, sha256
```

## Adding or changing a palette

1. Add or edit `palettes/<name>.tokens.json` (and a family row in `catalog.json` so the version and display name resolve).
2. Add the family to `FAMILIES` in `tools/make_app_presets.py` — that list drives the other two generators and the manifest.
3. `python3 tools/build.py`, then commit `palettes/`, `dist/`, `manifest.json`.
4. Tag: `git tag <palette>-v<version> && git push --tags`.

## Caveats

- Deadpool is fan-made, drawn from the films' color grade. No film artwork is reproduced and it is not an official product of Marvel, Disney or any studio.
- Wildcat follows the University of Kentucky's public brand guide. It is not affiliated with or endorsed by the university, and contains no university marks.
- BloodHorse colors are taken from that site's published CSS.
- The Heritage light variant is derived from a paint-chip palette; its scales are curated, not perceptually uniform.
- Gold in the BloodHorse palette (`#A59163`) is a 3:1 accent and is deliberately never used for text on white.

## License

MIT, see LICENSE. The palettes themselves are subject to the caveats above.
