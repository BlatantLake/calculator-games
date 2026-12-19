# Block Pack

A block placing puzzle for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

The board is a 9×9 grid. You get three pieces at a time, in all sorts of shapes: lines, squares, L shapes, T shapes and more. Move a piece over the board and place it anywhere it fits. Pieces can't be turned, so pick where each one goes carefully. When you have placed all three, you get three new ones.

Filling a whole row or column clears it. While you move a piece, the board shows where it will land, and lights up any lines it would clear. If it can't go there, its cells show in red.

The game ends when none of your pieces fit anywhere on the board, and shows how many lines you cleared. A piece that won't fit anywhere is shown faded in its slot.

### Scoring

- Each block you place is worth 1 point.
- Clearing lines: 1 line is worth 10, 2 lines at once 30, 3 lines 60, 4 lines 100, and so on.
- **Combo**: each placement in a row that clears a line raises the combo, and the line points are multiplied by it. The combo lasts until you place 3 pieces in a row without clearing anything. The box under your pieces shows the combo, and the box below that shows how many lines you have cleared.
- Clearing the whole board gives a bonus of 300.
- The box under your pieces also shows the points your last move scored (for example `+40`).

### Hints

Press `0` or `SHIFT` (`Z` on PC) for a hint: the piece jumps to the best spot for it, the one that clears the most lines and fits most snugly against the blocks and edges. Press `OK` to place it there, or move it somewhere else. If the picked piece fits nowhere, the hint uses one that does. You get 3 hints a game and one more for every 10 lines cleared; the bottom box shows how many you have left.

## Menus

The main menu shows your best score for the session and the score of your last game. Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

Press `DEL` (calculator) or `Esc` (PC) during a game to open the **pause menu**:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `pack.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `pack_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `pack.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Move the piece (hold to keep moving) |
| `4` `6` `8` `2` | Move the piece (left, right, up, down, hold to keep moving) |
| `\|<` `>\|` | Pick the previous / next piece |
| `OK` or `EXE` | Place the piece, choose in menus |
| `0` or `SHIFT` | Hint: move the piece to its best spot |
| `DEL` | Pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move the piece (hold to keep moving) |
| `Q` / `E` (or `Tab`) | Pick the previous / next piece |
| `Space` or `Enter` | Place the piece, choose in menus |
| `Z` | Hint: move the piece to its best spot |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
