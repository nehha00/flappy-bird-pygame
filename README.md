# Flappy Bird — Pygame MCA Practical Project

A fully procedural, single-file Flappy Bird game built with Python and Pygame. This project uses zero external image or sound assets — everything is dynamically rendered using Pygame vector graphics (`pygame.draw`).

---

## Features

- **Procedural Graphics**: Bird, pipes, background clouds, stars, and moon are drawn purely using math and geometric shapes.
- **Dynamic Day / Night Theme**: Interactive on-screen toggle button and keyboard shortcut (`T`) to switch themes on the fly.
- **Customizable Physics & Colors**: All parameters (Gravity, Jump Strength, Pipe Speed, Pipe Gap, RGB Colors) are exposed as top-level configuration variables.
- **Smooth Gameplay**: Runs at a locked 60 FPS with pixel-accurate bounding box collisions.
- **High Score Tracking**: Keeps track of your best score across restarts.

---

## Requirements

- **Python**: 3.11 or higher
- **Pygame**: 2.0+

---

## Quick Start

### 1. Install Pygame
Open your terminal and run:
```bash
pip install pygame