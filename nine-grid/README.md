# Nine Grid

A number-place logic puzzle for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

The board is a 9×9 grid split into nine 3×3 boxes. Some cells already have digits. Fill every empty cell with a digit from 1 to 9 so that each row, each column and each box holds every digit exactly once. Every puzzle has exactly one answer, and you can always work it out by logic: no guessing needed.

- Move the cursor with the arrows and type a digit with the number keys. `0` clears the cell.
- The cursor's row, column and box are shaded, and every cell with the same digit as the cursor's is lit up, so you can see at a glance where a digit can still go.
- A digit that clashes with the same digit in its row, column or box shows in red.
- **CHECK** (in the pause menu, on at the start) also shows in red any digit that isn't the answer, even if it doesn't clash yet. Turn it off for a harder game: then only clashes show.
- The panel counts your **mistakes** (digits that weren't the answer), whether CHECK is on or not.

When every cell is right, the boxes light up one by one and the puzzle counts as solved.

### Notes

Press `SHIFT` to turn notes on or off (the panel shows `NOTES ON`). With notes on, a digit key pencils that digit into the cell in small print, or takes it out again, so you can keep track of where each digit could go. A cell can hold notes for any of 1 to 9. Writing a real digit in a cell takes that digit out of the notes in its row, column and box for you.

### Hints

Press `OK` or `EXE` twice on an empty (or wrong) cell to have it filled in with the right digit. The first press asks, so a slip doesn't use one up. Each puzzle has 3 hints.

### Levels

| Level | Digits given | What it takes |
|---|---|---|
| EASY | about 35 | Each step has a cell with only one digit left, or a digit with only one place left in a row, column or box. |
| MEDIUM | about 29 | The same kind of steps, but fewer to start from. |
| HARD | about 26 | Needs deeper logic, like pairs of notes that rule digits out elsewhere. |

There are 8 puzzles of each level, and each is shuffled every time it's dealt (digits swapped round, rows, columns and boxes moved, maybe flipped over), so you'll hardly ever see the same one twice.

## Menus

The main menu shows how many puzzles you have solved and the level. Pick **PLAY**, then a level. **THEME** switches the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. **CONTROLS** shows the keys.

The **pause menu** has **RESUME**, **CHECK** (on or off), **THEME** and **MAIN MENU**. Going to the main menu keeps the puzzle: the menu then shows **CONTINUE** (carry on where you were) and **NEW PUZZLE** (start another; the theme can then be changed from the pause menu). When you solve a puzzle, pick **NEXT PUZZLE** or **MAIN MENU**.

How many puzzles of each level you've solved, CHECK and the theme go into the [home screen's save code](../home/README.md#keeping-scores-after-leaving-the-python-app).

## Files

| File | For | Notes |
|---|---|---|
| `nine.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator, with the 24 puzzles inside it. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `nine_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `nine.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Move the cursor (hold to keep moving; off one edge, on at the other) |
| `1` to `9` | Write that digit (with notes on: pencil it in or out) |
| `0` | Clear the cell |
| `SHIFT` | Notes on / off |
| `OK` or `EXE` | Twice: a hint (fills the cell in); in menus: choose |
| `DEL` | Pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move the cursor |
| `1` to `9` | Write that digit (or a note) |
| `0` or `Delete` | Clear the cell |
| `N` or `Shift` | Notes on / off |
| `Space` or `Enter` | Twice: a hint; in menus: choose |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
