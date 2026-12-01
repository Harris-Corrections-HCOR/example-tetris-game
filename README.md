# example-tetris-game

A minimal Python/Pygame Tetris scaffold, with all game code in `tetris.py`.

## Run

With Python 3 and a graphical desktop available, run:

```sh
python -m pip install -r requirements.txt
python tetris.py
```

The window displays a 10×20 grid. A random tetromino spawns at the top center
and falls one row every half second.

- **Left / Right Arrow:** move horizontally.
- **Down Arrow:** soft drop (hold to repeat).
- **Close window:** quit.

Pieces lock when they reach the floor or another piece. When the spawn area
is blocked, the game stops and the window title shows “Game over”.
Rotation, line clearing, and scoring are intentionally not implemented yet.
