# Pokemon Card Game

A turn-based Pokémon-style card battle game with a full 18-type effectiveness engine, a deck builder, and an AI opponent. Over 480 cards are procedurally rendered from CSV data.

## Features

- **Type effectiveness engine** — full 18-type Pokémon matchup chart with multiplicative damage calculations
- **AI opponent** — bot evaluates type advantages and selects optimal attack targets each turn
- **480+ cards** — procedurally rendered from CSV data with dynamic sprite sheet slicing
- **8-phase turn system** — player draw → main → battle → end, mirrored for the opponent
- **Deck builder** — drag-and-drop card management with scroll support
- **Typewriter dialogue** — animated multi-line text boxes for battle events

## Controls

| Input | Action |
|---|---|
| Left click | Select / play cards, interact with buttons |
| Scroll wheel | Browse cards in the deck builder |

## Installation

```bash
pip install pygame-ce
python main.py
```

## Technical Highlights

- CSV-driven card database with dynamic sprite sheet parsing
- Custom bitmap font renderer for UI text
- Card animation system with damage popups and star particles
- Fade transition system between game states
