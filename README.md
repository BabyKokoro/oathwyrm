# Oathwyrm

An offline 3D action RPG where your companions fight, level up, and remember the journey with you.

**Status:** first playable prototype. It covers the character list, character creation, the tutorial, and the walled town of Hearthmere.

![Hearthmere in the game](docs/preview/game-hearthmere.jpg)

*Screenshot from the prototype.*

## Play it on your computer

You need [Node.js](https://nodejs.org) 22 or newer.

```bash
npm ci
npm run build
npm run preview
```

Then open the address shown in the terminal. After the first visit, the game also starts without internet.

| Key | Action |
|---|---|
| W A S D | Move |
| Mouse, wheel | Look, zoom |
| Tab | Draw or put away your weapon |
| Left click | Attack |
| Space | Jump |
| Shift, or W twice | Dash |
| 1 to 0, ~ | Slots, switch row |
| F, Enter | Talk, chat |
| I, P, K | Inventory, character, skills |
| Esc | Menu |

## Built with

- three.js and JavaScript
- Blender for 3D models

## Tests

```bash
npm test
```

## Documents

Project documents are written in Indonesian.

| Document | Purpose |
|---|---|
| [PRD](docs/PRD.md) | Goals and scope |
| [DESIGN](docs/DESIGN.md) | Game rules |
| [STORY](docs/STORY.md) | Story, characters, party, guild and combo ideas (proposal) |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | Code structure |
| [SCHEMA](docs/SCHEMA.md) | Data formats |
| [AI_BEHAVIOR](docs/AI_BEHAVIOR.md) | Companion AI |
| [ART_BIBLE](docs/ART_BIBLE.md) | Visual direction |
| [CHANGELOG](CHANGELOG.md) | What changed in every version |
| [ROADMAP](docs/ROADMAP.md) | Versions and stages |
| [WORKFLOW](docs/WORKFLOW.md) | Flow diagrams |
| [PROGRESS](docs/PROGRESS.md) | Current status |

## License

Personal project. All rights reserved. Third-party assets keep their own licenses, listed in [ASSET_LICENSES](docs/ASSET_LICENSES.md).
