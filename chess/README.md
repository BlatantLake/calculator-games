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

The main menu shows how many games you have won and lost against the CPU this session. **CONTINUE** (shown once you've left a game from the pause menu) carries on with that game. **LOAD GAME** opens your named saves (see [Saving games](#saving-games)). Pick **THEME** to switch the colour theme: NIGHT, PAPER, WOOD, FOREST, OCEAN, CANDY, SUNSET, RETRO or MONO. It starts on WOOD. The theme stays the same until you quit. **CONTROLS** shows the keys.

After **PLAY**, pick **CPU: EASY**, **CPU: NORMAL**, **CPU: HARD** or **2 PLAYERS**.

Press `DEL` (calculator) or `Esc` (PC) during your turn, with no piece picked, to open the **pause menu**:

- **RESUME**: carry on playing.
- **UNDO MOVE**: take back the last move. Against the CPU, this takes back the CPU's reply and your move before it.
- **THEME**: switch to the next colour theme.
- **SAVE GAME**: save the game under a name.
- **MAIN MENU**: go back to the menu. The game is kept: **CONTINUE** in the main menu carries on with it, at the same CPU level, and you can still undo its moves. Starting a new game with **PLAY** drops it.

When a game ends, pick **PLAY AGAIN**, **UNDO MOVE** (to go back and try something else) or **MAIN MENU**.

## Saving games

Pick **SAVE GAME** in the pause menu, then type a name of up to 8 letters and digits on the keys shown in the panel. Move between keys with the arrows and press `OK` on each letter. `DEL` deletes a letter, or leaves when the name is empty. Press `OK` on the **OK** key to save. You can keep several games; saving under a name already used replaces that save.

To carry on, pick **LOAD GAME** in the main menu:

- **GAME: name**: press `OK` to go to the next saved game.
- **LOAD IT**: carry on with that game, at the same CPU level or with 2 players. You can still undo moves made before the save.
- **DELETE IT**: delete that save, after asking you to make sure.

Saves are kept in memory, not in a file. On the calculator they last like the game in progress (below). On PC they last while the game is open, including hidden behind the home screen.

## Keeping games and scores

The game you're playing is kept in memory after every move until you start a new one: leave it with **MAIN MENU**, go to other games with `HOME`, or stop with `AC` (and turn the calculator off), then **CONTINUE** carries on. Opening the Editor or another calculator app clears it. Your won, lost and drawn count against the CPU and your theme go into the [home screen's save code](../home/README.md#keeping-scores-after-leaving-the-python-app), so they last after leaving the Python app too. A game in progress isn't part of the save code.

## Files

| File | For | Notes |
|---|---|---|
| `chess.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. Needs `gamekit.py` and `gameui.py` (in the `home` folder) next to it. |
| `chesslib.py` | Both | The rules of chess and the CPU. Copy it to the calculator next to `chess.py`, and keep it next to `chess_pc.py` on PC. |
| `chess_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. It plays `chess.py` itself, using `plot_pc.py` and `gameui.py` from the `home` folder, so keep the folders together. It sets only the PC keys and the key names on the controls screen. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Move the cursor (hold to keep moving) |
| `4` `6` `8` `2` | Move the cursor (left, right, up, down, hold to keep moving) |
| `\|<` `>\|` | Jump to the previous / next piece that can move |
| `0` or `SHIFT` | Hint: the CPU picks up its best move for you and points at where it goes; press `OK` to make it |
| `OK` or `EXE` | Pick a piece, move it to the cursor, choose in menus |
| `DEL` | Put the picked piece down, pause menu (in the main menu: quit) |
| `×` | Killswitch: the screen goes black at once and the game stops; press `×` again to carry on |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move the cursor (hold to keep moving) |
| `Q` / `E` (or `Tab`) | Jump to the previous / next piece that can move |
| `Z` | Hint: the CPU picks your best move; `Space` makes it |
| `Space` or `Enter` | Pick a piece, move it to the cursor, choose in menus |
| `Esc` or `Backspace` | Put the picked piece down, pause menu (in the main menu: quit) |
| `X` | Killswitch: the screen goes black at once and the game stops; press `X` again to carry on |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
