# example-tetris-game

A minimal Python/Pygame Tetris scaffold, with all game code in `tetris.py`.

## Run

With Python 3 and a graphical desktop available, run:

```sh
python -m pip install -r requirements.txt
python tetris.py
```

The window displays a 10×20 grid and a side panel with the score, level, lines
cleared, and next piece. A random tetromino spawns at the top center and
initially falls one row every half second.

- **Left / Right Arrow:** move horizontally.
- **Down Arrow:** soft drop (hold to repeat).
- **Up Arrow:** rotate clockwise (with basic wall kicks).
- **Spacebar:** hard drop and lock the piece. The faint outline shows where it will land.
- **R:** restart after game over.
- **Close window:** quit.

Pieces lock when they reach the floor or another piece. Completed rows are
cleared, and rows above them move down. Clearing 1, 2, 3, or 4 lines at once
earns 100, 300, 500, or 800 points respectively, multiplied by the current
level. The level starts at 1 and increases every 10 lines, speeding up the
falling pieces. When the spawn area is blocked, the game stops and displays
“Game Over”; press R to start a new game.
