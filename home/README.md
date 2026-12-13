# Home

One home screen for all the games, for the **Casio fx-CG100** graphing calculator, with a PC version too. It looks like the calculator's own HOME screen: a white screen filled with a grid of small app icons, each with its name and a number badge. Pick a game and it opens. Press **HOME** in any game to pause it and come back here, then pick it again to carry on where you were. When you quit a game, you come back here too.

You don't need it: every game still runs on its own, the same as before.

## The screen

Each app has its own icon, name and number. Every name is in the same font, the calculator's medium one; a long name has its letters packed a little closer to fit, like the calculator's own HOME screen does. The picked one has a black box behind its icon, like the calculator's. Press an app's number to open it straight away (`0` for the 10th).

| Tile | Game | Calculator file |
|---|---|---|
| Block Pack | [Block Pack](../block-pack/) | `pack.py` |
| Boom Valley | [Boom Valley](../boom-valley/) | `boom.py` |
| Brick Smash | [Brick Smash](../brick-smash/) | `bricks.py` |
| Calc Chat | [Calc Chat](../calc-chat/) | `chat.py` (with `chatui.py`, `brain.py`, `alg.py` and `know.py`) |
| Chess | [Chess](../chess/) | `chess.py` (with `chesslib.py`) |
| Mine Finder | [Mine Finder](../mine-finder/) | `mines.py` |
| Moon Drop | [Moon Drop](../moon-drop/) | `lander.py` |
| Number Slide | [Number Slide](../number-slide/) | `slide.py` |
| Paddle Ball | [Paddle Ball](../paddle-ball/) | `paddle.py` |
| Snake | [Snake](../snake/) | `snake.py` |

## On the calculator

1. Copy `home.py`, `homekey.py` and `gamekit.py` onto the calculator (and Calc Chat's `chatui.py` with its other files), in the same folder as the games' calculator files (the table above). Copy only the games you want. If a game's file is missing, picking it stops with an import error.
2. Open the **Python** app, pick `home.py` and run it.

`gamekit.py` holds the code every game and the home screen share: the font measuring, `rect` (which fills boxes quickly with rows of solid characters), `tw` (text width) and `sleep`. The calculator compiles each file it loads, so a shared file that's loaded once means each game has about a fifth less to compile when you open it from here. The fonts are measured once, when the home screen first starts, and shared with the games through `homekey.py`, so games opened from it skip their own font measuring. (Run on its own, a game still measures the fonts itself.) The first time you open a game, the calculator has to read and compile its file, which takes a moment; after that it stays loaded, so going between the home screen and that game is quick. Each game keeps its progress between visits: best scores, wins and streaks, theme and settings, and Chess's saved games (save a game, go home, open Chess again and load it).

### Stopping, turning off and coming back

Press `AC` anywhere (on the home screen, in a game or in Calc Chat) to stop and go to the Shell; it says `Home stopped. To go back: type R() and press EXE`. Now you can turn the calculator off with `SHIFT` `AC`. The Shell keeps everything in memory while the calculator is off. To come back, open the Python app's Shell, type `R()` (press `ALPHA` then the key with the orange **R**, then `(` and `)`) and press `EXE`: you're back where you were (the home screen, or the game or chat you were in), with every game's scores, settings and saves, and no font measuring. A game you were in opens at its menu: the round you were playing is lost.

Two things clear that memory: opening the Editor (or running a file from it) and using another calculator app. After that, run `home.py` again; it starts fresh. Turning the calculator off while a game is running stops the script without warning, so press `AC` first. Whether `AC` can be caught like this depends on the calculator's Python: if it ever stops at a `KeyboardInterrupt` message instead, `R()` still works, but you start on the home screen.

The **VARIABLE** menu may be empty after `AC`, so type `R()` rather than looking for `resume()` there. `r()` and `resume()` work too. If the Shell says `NameError`, type `from home import *` and press `EXE`, then `R()`.

If you pause a game with HOME and then open another one, the first stays paused. Picking a game that was paused before the one you're in goes back to it, and the games paused after it are closed (their scores and saves are kept). Calc Chat has a HOME key too (or send `home`); sending `bye` ends the chat and comes back.

The HOME key is key code 12 by the calculator's key layout; it hasn't been tried on a real fx-CG100 yet. If the calculator's system catches it before Python sees it, use `DEL` and the menus to quit a game instead.

Every game you open stays in the calculator's memory until the Shell is cleared. If the calculator runs out of memory after you have opened several games, open the Editor (that clears it) and run `home.py` again.

### Calculator controls

| Key | What it does |
|---|---|
| `^` `v` `<` `>` | Pick a game (`<` and `>` wrap round within a row) |
| `OK` or `EXE`, or the game's number `1`-`9`, `0` | Open the picked game |
| `HOME` (in a game) | Pause the game and show the home screen; pick the game again (or press `DEL`) to carry on |
| `DEL` | Leave the home screen |
| `AC` | Stop and go to the Shell; type `R()` and press `EXE` to come back |
| `×` | Killswitch: the screen goes black at once; press `×` again to bring it back |

## On PC

```
python3 home/home_pc.py
```

Each game opens in its own window and the home window hides until you quit the game or close its window. The game keeps running hidden, so the next time you open it, its best scores, theme, settings and Chess saves are still there. Everything is cleared when you leave the home screen.

### PC controls

| Key | What it does |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Pick a game |
| `Space` or `Enter`, or the game's number `1`-`9`, `0` | Open the picked game |
| `H` or `Home` (in a game) | Hide the game and show the home screen; open it again to carry on where you were |
| `Esc` or `Backspace` | Leave the home screen |
| `X` | Killswitch: the screen goes black at once; press `X` again to bring it back |

## Making changes

As with the games, everything below the comment line containing `home (same as` is the same in `home.py` and `home_pc.py`. Above it, `launch()` and `resume()` differ. On the calculator `launch()` imports the game's module (once) and calls its `main()`: a game's last line, `if not (hub and hub.go): main()`, runs it only when it's run on its own. `suspend()` runs the home screen when a game's HOME key calls `homekey.go`, and `resume()` runs Home, catches `AC` and remembers in `AT` where it was. On PC each game runs as its own process: quitting or pressing HOME hides its window until the home screen sends it `open`.

To add a game, end its calculator file with that same last line, add a line to `APPS` (name, calculator module, PC folder, PC file, icon function) and write its `ic_` icon function. It draws a 36×28 picture; keep its top-right corner clear for the number badge. The grid has 4 columns and 3 rows. Only the first 10 apps get a number key and badge.
