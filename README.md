# 2048

2048 in Python + Pygame. Recreating a version of the game I made in high school.

![Menu screen](screenshots/menu.png) ![Menu screen with the other palette](screenshots/menu-alt.png)

## Features

- Arrow keys to slide and merge tiles
- Score counter
- 'Change palette' button on the menu to switch color schemes
- 'Play Again' button at the end so you don't have to relaunch

![Game in progress](screenshots/gameplay.png) ![End screen](screenshots/gameover.png)

## Running It

Needs Python 3.10+ and pygame-ce.

```
python3 -m venv venv
source venv/bin/activate
pip install pygame-ce
python3 2048.py
```

## What's Next

This is V1. V2 will have smoother animations and a few more features. The plan is in [gameplan.md](gameplan.md).
