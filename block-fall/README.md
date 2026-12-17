# Block Fall

Stack the falling blocks and clear rows, for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Pieces made of four blocks fall one at a time into the well. Move and turn each one as it falls so it fits into the stack below. When a row is full from side to side, it flashes and clears, and everything above it drops down.

The game ends when the stack reaches the top and there's no room for the next piece.

Faint squares at the bottom show where the piece will land. Each of the 7 shapes comes once in every 7 pieces, in a shuffled order, so you never wait too long for the long one.

While you play, the panel on the right shows your score and rows cleared, the next piece, your level and your best score.

### Points and levels

| Rows cleared at once | Points |
|---|---|
| 1 | 100 × level |
| 2 | 300 × level |
| 3 | 500 × level |
| 4 | 800 × level |

Dropping faster (`v`) scores 1 point a row, and dropping straight down (`EXE`) scores 2 points a row. Every 10 rows the level goes up and the pieces fall faster.

## Menus

Pick **PLAY**, then **LEVEL** to choose the level to start on (1 to 9), then **START**.

The main menu shows your best and last scores. Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. **CONTROLS** shows the keys.

The **pause menu** has **RESUME**, **THEME** (the game redraws in the new colours) and **MAIN MENU**. When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

Your best score, last score, start level and theme go into the [home screen's save code](../home/README.md#keeping-scores-after-leaving-the-python-app).

## Files

| File | For | Notes |
|---|---|---|
| `fall.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `fall_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `fall.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` or `4` `6` | Move (hold to keep moving) |
| `^` `8` or `OK` | Turn |
| `v` or `2` | Drop faster (hold) |
| `EXE` | Drop straight down |
| `DEL` | Pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

In menus, `OK` or `EXE` chooses.

## PC controls

| Key | Action |
|---|---|
| `A` `D` or `Left` `Right` | Move |
| `W` or `Up` | Turn |
| `S` or `Down` | Drop faster |
| `Space` | Drop straight down |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
