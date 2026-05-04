# Obsession — A Research Map

A personal cartography of notes, images, and concepts accumulated during a long-term research into photography, perception, technology, and visual culture.

The map is built from an Obsidian vault exported via the [Juggl](https://juggl.io) plugin and rendered as an interactive 3D graph. Nodes are research notes; edges are the connections between them. The selection, structure, and links are authored — the map reflects how these ideas relate *for me*, not a neutral taxonomy.

## Live

[obsession.olesiagerasimenko.com](https://obsession.olesiagerasimenko.com)

## Stack

- **3D rendering:** [3d-force-graph](https://github.com/vasturiano/3d-force-graph) (Three.js + d3-force-3d)
- **Build:** `scripts/build.py` — converts a Juggl JSON export and injects graph data directly into `index.html`
- **Developed with:** [Claude Code](https://claude.ai/code)
- No framework, no build step. Everything runs from a single HTML file.

## Rebuild

When notes change:

1. Re-export from Juggl (Workspace → Save).
2. Replace `data/juggl_export.json` with the fresh export.
3. Run `python3 scripts/build.py`.

## License

**Code** (scripts, HTML/CSS/JS structure): [MIT](https://opensource.org/licenses/MIT)

**Texts and research notes**: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) — same license as Wikipedia, which is the source of many quoted passages. Attribution is included where available; sources without explicit attribution are noted as research excerpts.
