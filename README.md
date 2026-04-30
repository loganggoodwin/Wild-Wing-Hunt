# Wild Wing Hunt

**Author:** Logan Garth Goodwin

Wild Wing Hunt is a retro, NES-style duck-hunting arcade game inspired by the old living-room light-gun games. This version uses your mouse as the aiming reticle and uses the included **Wild Wing Hunt** title graphic as the main splash screen.

## Features

- Mouse aiming with a green arcade-style crosshair
- Left-click shooting
- Retro score, round, shot, and target panels
- Ten targets per round
- Pass the round by hitting at least five out of ten targets
- Ducks now always start from one edge of the screen and fly across to the opposite edge
- Birds randomly fly left-to-right or right-to-left
- Random high, middle, low, rising, and dropping flight lanes
- Randomized bird speed makes each target feel less predictable
- Ducks still get faster as rounds increase
- Fullscreen toggle with **F11** or **Alt + Enter**
- Optional fullscreen startup with `python wild_wing_hunt.py --fullscreen`
- Included custom title image: `assets/wild_wing_hunt_title.png`
- Windows double-click launcher included

## How to Play

1. Start the game.
2. Click the screen or press **Enter** to begin.
3. Move the mouse to aim.
4. Left-click to shoot.
5. Watch for birds entering from either side of the screen at different heights and speeds.
6. You get **3 shots per duck**.
7. Hit **5 out of 10 targets** to move to the next round.

## Controls

| Control | Action |
|---|---|
| Mouse movement | Aim |
| Left mouse click | Shoot / Start game |
| Enter or Space | Start / Continue |
| F11 | Toggle fullscreen |
| Alt + Enter | Toggle fullscreen |
| Escape | Quit |

## Quick Start on Windows

Double-click:

```text
Click_to_Play_Windows.bat
```

The launcher will try to install `pygame` if it is missing, then start the game.

To start directly in fullscreen, double-click:

```text
Click_to_Play_Fullscreen_Windows.bat
```

## Manual Python Run

Install Python 3.12 or newer, then run:

```bash
pip install pygame
python wild_wing_hunt.py
```

To start in fullscreen:

```bash
python wild_wing_hunt.py --fullscreen
```

## Folder Layout

```text
wild_wing_hunt/
├── assets/
│   └── wild_wing_hunt_title.png
├── Click_to_Play_Windows.bat
├── Click_to_Play_Fullscreen_Windows.bat
├── README.md
├── requirements.txt
└── wild_wing_hunt.py
```

## Notes

This is built as a clean Python/Pygame project so it can be edited, expanded, or pushed to GitHub. This version sends every bird from one side of the screen to the other, with randomized direction, height, lane, and speed so the game feels less scripted. Good future upgrades would be sound effects, reload animations, different bird types, a dog animation, and a high-score save file.
