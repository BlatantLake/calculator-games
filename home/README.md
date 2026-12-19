# Home

One home screen for all the games, for the **Casio fx-CG100** graphing calculator, with a PC version too. It looks like the calculator's own HOME screen: a white screen filled with a grid of small app icons, each with its name and a number badge. Pick a game and it opens. Press **HOME** in any game to pause it and come back here, then pick it again to carry on where you were. When you quit a game, you come back here too.

You don't need it: every game still runs on its own, the same as before.

## The screen

Each app has its own icon, name and number. Every name is in the same font, the calculator's medium one; a long name has its letters packed a little closer to fit, like the calculator's own HOME screen does. The picked one has a black box behind its icon, like the calculator's. Press an app's number to open it straight away (`0` for the 10th). Block Fall, Road Hop, Tower Guard and Nine Grid, the newest, sit at the end so the others keep their numbers; pick them with the arrows. Three rows of apps fit on the screen: move down past the third row and the grid scrolls, and a small arrow at the right edge shows there are more apps above or below.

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
| Block Fall | [Block Fall](../block-fall/) | `fall.py` |
| Road Hop | [Road Hop](../road-hop/) | `hop.py` |
| Tower Guard | [Tower Guard](../tower-guard/) | `guard.py` (with `guarddat.py`) |
| Nine Grid | [Nine Grid](../nine-grid/) | `nine.py` |

## On the calculator

1. Copy `home.py`, `homemsg.py` (optional), `homekey.py`, `gamekit.py` and `gameui.py` onto the calculator (and Calc Chat's `chatui.py` with its other files), in the same folder as the games' calculator files (the table above). Copy only the games you want. If a game's file is missing, picking it stops with an import error.
2. Open the **Python** app, pick `home.py` and run it.

`gamekit.py` and `gameui.py` hold the code every game shares. `gamekit.py` has the font measuring, `rect` (which fills boxes quickly with rows of solid characters), `tw` (text width) and `sleep`, and the home screen uses it too. `gameui.py` has the themes, menus, controls screen, key waits and killswitch. The calculator compiles each file it loads. These two are loaded once, so each game has about two fifths less to compile when you open it from here. The fonts are measured once, when the home screen first starts, and shared with the games through `homekey.py`, so games opened from it skip their own font measuring. (Run on its own, a game still measures the fonts itself.) The first time you open a game, the calculator has to read and compile its file, which takes a moment; after that it stays loaded, so going between the home screen and that game is quick. Each game keeps its progress between visits: best scores, wins and streaks, theme and settings, and Chess's saved games (save a game, go home, open Chess again and load it).

### Stopping, turning off and coming back

Press `AC` anywhere (on the home screen, in a game or in Calc Chat) to stop and go to the Shell; it says `Home stopped. To go back: type R() and press EXE`, followed by your save code. Now you can turn the calculator off with `SHIFT` `AC`.

**`SHIFT` then `AC` while Home is running** makes the screen go dark straight away, as if the calculator were off, and stops Home the same way `AC` does. Python on the calculator has no way to turn the calculator off or to leave its drawing screen, so this is as close as a script can get: the calculator's own auto power-off turns it off after a while, or press `BACK` (to the Shell) and `SHIFT` `AC` to turn it off at once. Home counts it as `SHIFT` `AC` when `AC` comes within about 2 seconds of `SHIFT`. The Shell keeps everything in memory while the calculator is off. To come back, open the Python app's Shell, type `R()` (press `ALPHA` then the key with the orange **R**, then `(` and `)`) and press `EXE`: you're back where you were (the home screen, or the game or chat you were in), with every game's scores and settings (and a Chess game you left), and no font measuring. A game you were in carries straight on with the round you were playing.

Two things clear that memory: opening the Editor (or running a file from it) and using another calculator app. After that, run `home.py` again; it starts fresh. Turning the calculator off while a game is running stops the script without warning, so press `AC` first. Whether `AC` can be caught like this depends on the calculator's Python: if it ever stops at a `KeyboardInterrupt` message instead, `R()` still works, but you start on the home screen.

### Startup message

When Home starts, it shows the text in `homemsg.py` in a box; press any key to close it. Edit the text between the quotes (long lines wrap, up to 10 lines are shown). `MSG = """"""` or no file shows nothing. The calculator and PC versions read the same file.

### Keeping scores after leaving the Python app

The calculator won't let a Python script write files, and leaving the Python app (or opening the Editor) wipes everything the games remember. A file you type yourself is the one thing that lasts, so Home can turn every game's scores and settings into a **save code** of digits for you to type in:

1. On the home screen, press `SETTINGS` (key code 21, the first key of the second row at the top; matched from a photo of the keys, not yet tried on the calculator). The save code screen shows the code, like `S="27412 06790 58977 22225 65880"`. It's also printed in the Shell whenever Home stops with `AC`.
2. In the Python app's Editor, make a new file called `homesave.py` and type that one line into it, quotes and all. The spaces are only there to make it easier to read: type them or leave them out.
3. Run `home.py` as usual. Each time Home starts fresh, it reads `homesave.py` and every game you open gets its saved scores and theme back.

The code only holds what has changed since a game was new: a game you've never played adds 1 digit, small numbers like a theme or a win count take 1 digit each, and a score like 15000 takes 6. With a few games played, expect about 60 digits; with scores in every game, about 110 to 170 (the old version 1 codes were about twice as long). Long codes switch to smaller digits so they still fit on the screen.

When you've set new best scores, make a new code and type it over the old line. If you mistype a digit, the code's last two digits (a check) won't match and Home says `homesave.py: its code is wrong` instead of loading nonsense; fix the line and run `home.py` again.

What each game keeps: its best score or wins, its theme, and a few settings (Block Fall's start level, mode and DIG and 40 ROWS bests, Number Slide's new-tile setting, Paddle Ball's points to win and longest rally, Tower Guard's maps won, best waves and AUTO WAVES, Nine Grid's puzzles solved and CHECK). Chess keeps its won/lost/drawn count and theme. Last scores are left out (they show `0` after a fresh start). Calc Chat keeps nothing. Nothing is lost if `homesave.py` is missing: Home just starts fresh.

An older code (one starting with `1`) still loads; the next code Home shows you is the new, shorter kind, so type that one in to replace it.

The **VARIABLE** menu may be empty after `AC`, so type `R()` rather than looking for `resume()` there. `r()` and `resume()` work too. If the Shell says `NameError`, type `from home import *` and press `EXE`, then `R()`.

HOME keeps the round you're in, in the calculator's memory. Play any other games, press HOME in them too, and each one carries on where you left it when you open it again. Action games carry on at once, without a pause first. Quitting a round from the game's own pause menu ends it as before. The kept rounds are lost when the memory is cleared (see above). `AC` (or `SHIFT` `AC`) in the middle of a game keeps the round too. Calc Chat has a HOME key too (or send `home`); sending `bye` ends the chat and comes back.

The HOME key is key code 12 by the calculator's key layout; it hasn't been tried on a real fx-CG100 yet. If the calculator's system catches it before Python sees it, use `DEL` and the menus to quit a game instead.

Every game you open stays in the calculator's memory until the Shell is cleared. If the calculator runs out of memory after you have opened several games, open the Editor (that clears it) and run `home.py` again.

### Calculator controls

| Key | What it does |
|---|---|
| `^` `v` `<` `>` | Pick a game (past the end of a row, `<` and `>` go on to the next row; the grid wraps round, and scrolls when there are more than 3 rows) |
| `OK` or `EXE`, or the game's number `1`-`9`, `0` | Open the picked game |
| `HOME` (in a game) | Keep the round and show the home screen; pick the game again (or press `DEL`) to carry on |
| `DEL` | Leave the home screen |
| `AC` | Stop and go to the Shell; type `R()` and press `EXE` to come back |
| `SHIFT` then `AC` | Stop and go dark at once, as if off (see above) |
| `SETTINGS` | Show the save code (see [Keeping scores](#keeping-scores-after-leaving-the-python-app)) |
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

Unlike the games (whose PC versions run the calculator file itself), the home screen keeps two copies: everything below the comment line containing `home (same as` is the same in `home.py` and `home_pc.py`, so change both. Above it, `launch()` and `resume()` differ. On the calculator `launch()` imports the game's module (once) and calls its `main()`: a game's last line, `if not (hub and hub.go): main()`, runs it only when it's run on its own. `suspend()` runs the home screen when a game's HOME key calls `homekey.go`, and `resume()` runs Home, catches `AC` and remembers in `AT` where it was. On PC each game runs as its own process: quitting or pressing HOME hides its window until the home screen sends it `open`.

To add a game, write its calculator file like the others. Load the shared code at the top of the game part (`from gameui import *; use(globals())`), call `use(globals())` again at the start of `main()`, and end the file with that same last line. Give it a short `_pc.py` like the others (window title, PC keys, `KEYS` and `TIPS` with PC key names). Then add a line to `APPS` (name, calculator module, PC folder, PC file, icon function) at the end, so the other games keep their number keys and save codes stay readable, and write its `ic_` icon function. To have the game's scores in the save code, give it a `SAVE` tuple of global names, each holding a number or a list of numbers (lists are filled in place); include `"th"` for its theme and Home calls its `set_theme` after loading. It draws a 36×28 picture; keep its top-right corner clear for the number badge. The grid has 4 columns, and 3 rows fit on the screen; with more apps it scrolls by rows. Only the first 10 apps get a number key and badge.
