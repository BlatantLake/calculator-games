# Boom Valley

A turn-based artillery duel for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Two tanks face each other across random hills. Aim, set your power, read the wind, and fire. Explosions dig craters, so tanks can fall in and take extra damage. You can drive your tank to dodge, and the CPU drives too.

Each tank starts with 100 health, and the game ends when one of them reaches 0. The wind (shown at the top) pushes your shells and sometimes changes between shots. Each turn you can drive up to 20 steps.

### Weapons

Press `1` to switch weapon before you fire. The message line shows the weapon picked, or how many special shots you have left (`3H 2T`).

| Weapon | Shots per game | What it does |
|---|---|---|
| SHELL | Any number | A normal blast. |
| HEAVY | 3 | A bigger blast that digs a deep crater and does more damage. |
| TRIPLE | 2 | Three smaller shells at once, a little weaker, as set and a little stronger, so they land in a spread. Good when you're not sure of the range. |

The CPU uses its heavy and triple shots too.

## Menus

The main menu shows how many games you have won and lost against the CPU this session, or after a two-player game, how many games each player has won. Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

After **PLAY**, pick **1 PLAYER** or **2 PLAYERS**. For 1 player, then pick how good the CPU is: **EASY**, **NORMAL** or **HARD**. The harder the level, the closer the CPU's shots land.

Press `DEL` (calculator) or `Esc` (PC) during your turn to open the **pause menu**, which shows each tank's health:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When a game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `boom.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `boom_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `boom.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` | Aim left / right |
| `^` `v` | Power up / down |
| `4` `6` / `8` `2` | Aim / power in steps of 5 |
| `\|<` `>\|` | Drive left / right (20 fuel per turn) |
| `1` | Next weapon: shell, heavy (3 per game), triple (2 per game) |
| `OK` or `EXE` | Fire |
| `DEL` | Pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| `A` `D` | Aim left / right |
| `W` `S` | Power up / down |
| `Shift` + `WASD` | Steps of 5 |
| `Q` `E` | Drive left / right |
| `1` | Next weapon |
| `Space` | Fire |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

## Two players

In a **2 PLAYERS** game, a second person takes the CPU's place. The two players share one calculator or keyboard and take turns: **P1** is the blue tank on the left and **P2** is the red tank on the right. The controls are the same as above, and the screen says whose turn it is before each shot. The players take turns going first.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
