# Turn-Based RPG

A turn-based RPG combat system featuring a mage and a knight with a full spell system, speed-based turn ordering, typewriter dialogue, and a reusable UI component library.

## Features

- **Turn order system** — character speed stats determine action sequence each round
- **Combat state machine** — init → choosing → action → end with clean state transitions
- **Spell system** — multiple abilities per character with icon rendering
- **Typewriter dialogue** — animated multi-line text boxes for battle narration
- **UI framework** — reusable dialogue boxes (small/medium/large), hover-state buttons, and action bars
- **Bitmap font renderer** — custom character clipping for consistent UI typography

## Controls

| Input | Action |
|---|---|
| Space | Advance dialogue / confirm action |
| Left click | Select target / ability |

## Installation

```bash
pip install pygame-ce
python main.py
```

## Technical Highlights

- Spritesheet parser with flexible tile-size support
- Folder-based spell icon loading system
- Entity animation with directional flipping
- Modular GUI component library reusable across game states
