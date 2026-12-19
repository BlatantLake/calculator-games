# Road Hop

Hop across busy roads and rivers, screen after screen, for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

You start on the grass at the bottom of the screen. Hop up, down, left and right, one hop per key press, to reach the grass at the top.

- **Roads:** cars and trucks drive along each lane. Get hit and you lose a life.
- **Rivers:** you can't swim. Hop onto the floating logs and ride them; falling in the water, or riding a log off the edge of the screen, costs a life.
- **Grass:** safe to stand on. Trees block your way. Some patches of grass have a **coin**: hop onto it for 5 points.

Each new row you reach on a screen scores a point, and reaching the top scores 5 more. Then a new screen of roads and rivers appears and you carry on from the bottom. Every screen is a new level: the traffic and logs get quicker, and there are more lanes in a row before the next patch of grass.

You have 3 lives, and every third screen you reach gives you one more (up to 5). Losing one sends you back to the bottom of the screen you're on. The bar at the top shows your score, level, lives and best score.

## Menus

The main menu shows your best and last scores. Pick **PLAY** to start. Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. **CONTROLS** shows the keys.

The **pause menu** has **RESUME**, **THEME** (the game redraws in the new colours) and **MAIN MENU**. When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

Your best score and theme go into the [home screen's save code](../home/README.md#keeping-scores-after-leaving-the-python-app).

## Files

| File | For | Notes |
|---|---|---|
| `hop.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `hop_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `hop.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

Only the front and back edges of each car and log are painted as they move, so a busy screen stays quick to draw.

## Calculator controls

| Key | Action |
|---|---|
| `^` `v` `<` `>` or `8` `2` `4` `6` | Hop |
| `OK` or `EXE` | Choose in menus |
| `DEL` | Pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| `W` `A` `S` `D` or the arrow keys | Hop |
| `Space` or `Enter` | Choose in menus |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
