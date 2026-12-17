# Chess

Chess for the **Casio fx-CG100** graphing calculator, with a PC version too. Play against the CPU or with a friend on the same calculator.

## How to play

You play white against the CPU, or two players take turns on one calculator. Move the cursor to one of your pieces and press `OK` to pick it up. The squares it can move to show a dot, and pieces it can take get a dark outline. Move the cursor to one of those squares and press `OK` again to move there. Press `DEL` to put the piece back down, or press `OK` on another of your pieces to pick that one instead.

All the rules of chess are in: castling, en passant, and pawn promotion (a menu asks what the pawn becomes). You can't make a move that leaves your king in check, and a king in check shows in red.

The panel on the right shows the move number, whose turn it is, the pieces each side has lost, and the last move played (for example `Ng1-f3`, or `O-O` for castling).

The game ends with:

- **Checkmate**: the side in check has no move to get out of it, and the other side wins.
- **Stalemate**: the side to move is not in check but has no legal move. It's a draw.
- **No mate left**: only the kings are left, or a king and one knight or bishop. It's a draw.
- **50 moves**: 50 moves each without a pawn move or a capture. It's a draw.

### The CPU

The CPU looks a few moves ahead and counts what the pieces are worth.

- **EASY** looks 2 moves ahead (its own and yours) and picks quite randomly, so it makes mistakes.
- **NORMAL** looks 3 moves ahead.
- **HARD** looks 4 moves ahead and always picks what it thinks is best. On the calculator it can take a while to think.

## Menus

The main menu shows how many games you have won and lost against the CPU this session. **LOAD GAME** carries on with a saved game (see below). Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. It starts on WOOD. The theme stays the same until you quit. **CONTROLS** shows the keys.

After **PLAY**, pick **CPU: EASY**, **CPU: NORMAL**, **CPU: HARD** or **2 PLAYERS**.

Press `DEL` (calculator) or `Esc` (PC) during your turn, with no piece picked, to open the **pause menu**:

- **RESUME**: carry on playing.
- **UNDO MOVE**: take back the last move. Against the CPU, this takes back the CPU's reply and your move before it.
- **THEME**: switch to the next colour theme.
- **SAVE GAME**: save the game (see below).
- **MAIN MENU**: stop this game and go back to the menu.

When a game ends, pick **PLAY AGAIN**, **UNDO MOVE** (to go back and try something else) or **MAIN MENU**.

## Saving a game

Pick **SAVE GAME** in the pause menu, then type a name of up to 8 letters and digits on the keys shown in the panel. Move between keys with the arrows and press `OK` on each letter. `DEL` deletes a letter, or leaves when the name is empty. Press `OK` on the **OK** key to save. Saving under a name that is already used replaces that save.

To carry on, pick **LOAD GAME** in the main menu:

- **GAME: name**: press `OK` to go to the next saved game.
- **LOAD IT**: carry on with that game. The CPU level or 2-player mode is saved with it, and you can still undo moves made before the save.
- **DELETE IT**: delete that save. A menu asks you to make sure first.
- **TYPE A CODE**: load a game from its code (shown when you save on the calculator; on PC, the letters after its name in `chsaves.txt`).

### On the calculator

The calculator's Python can't write files (`open()` gives `None` for everything), so saves are kept in Python's memory instead. They stay there with the calculator on or off, and while you go between games and the home screen. Opening another app or the Editor clears them.

After saving, the game also shows the save's code. Write it down if you want to keep the game for good: **LOAD GAME** > **TYPE A CODE** loads it again, even on PC. The code gets longer as the game goes on: about 1 letter per move.

### On PC

Saves go in `chsaves.txt` next to the game and stay there.

## Files

| File | For | Notes |
|---|---|---|
| `chess.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `chesslib.py` | Both | The rules of chess, the CPU and save codes. Copy it to the calculator next to `chess.py`, and keep it next to `chess_pc.py` on PC. |
| `chess_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `chess.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |
| `chsaves.txt` | PC | Your saved games. The game makes it the first time you save. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Move the cursor (hold to keep moving) |
| `4` `6` `8` `2` | Move the cursor (left, right, up, down, hold to keep moving) |
| `\|<` `>\|` | Jump to the previous / next piece that can move |
| `OK` or `EXE` | Pick a piece, move it to the cursor, choose in menus |
| `DEL` | Put the picked piece down, pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move the cursor (hold to keep moving) |
| `Q` / `E` (or `Tab`) | Jump to the previous / next piece that can move |
| `Space` or `Enter` | Pick a piece, move it to the cursor, choose in menus |
| `Esc` or `Backspace` | Put the picked piece down, pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
