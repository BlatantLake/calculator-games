# Snake

Steer the snake to the apples and grow, for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

The snake keeps moving in the direction it faces. Steer it onto the red apples: each one is worth a point and makes the snake one part longer. Don't run into yourself. With the edges set to **WALL**, don't run into the edges either.

While you play, the whole screen is the board. A thin bar along the top shows your score, the speed, board and edge mode, and your best score.

Every 5th apple brings a **gold apple** too, in the theme's highlight colour. It's worth 3 points, but it only stays for a while: if you don't get to it in time, it's gone.

The snake gets a little faster every 5 apples. The game ends when you crash, or when the snake fills the whole board.

You can press the next turn or two ahead and the snake makes them in order, so quick turns like a U-turn work. The snake can't turn straight back on itself.

## Menus

Pick **PLAY** to set up a game. Pick a line to change it, then **START**:

- **SPEED**: SLOW, NORMAL or FAST.
- **BOARD**: how many squares the board has. It always fills the screen, so a smaller board has bigger squares.

  | Board | Square size |
  |---|---|
  | 48x22 | 8 pixels (the biggest board) |
  | 32x15 | 12 pixels |
  | 24x11 | 16 pixels |
  | 16x7 | 24 pixels (the smallest board) |

- **EDGES**: **WALLS** (the edges end the game), **WRAP** (go off one edge and come back on the opposite one) or **ROCKS** (walls, plus grey rocks scattered over the board: don't hit them).

Bigger squares take the calculator longer to draw, so on the smaller boards the snake waits a little less between moves to keep the same pace. It also reads the keys while it draws, so quick taps aren't missed.

The main menu shows your best score on the board you picked and your last score, this session. Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

The **pause menu** shows your score and best:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `snake.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `snake_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `snake.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

## Calculator controls

| Key | Action |
|---|---|
| `^` `v` `<` `>` or `8` `2` `4` `6` | Steer |
| `OK` or `EXE` | Choose in menus |
| `DEL` | Pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| `W` `A` `S` `D` or the arrow keys | Steer |
| `Space` or `Enter` | Choose in menus |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
