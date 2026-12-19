# Calculator Games

Games written in Python for the **Casio fx-CG100** graphing calculator. Most also have a PC version.

## Games

| Game | Description |
|---|---|
| [Block Fall](block-fall/) | Falling blocks: move, turn and hold the pieces as they fall and fill rows to clear them, with combos; it gets faster every 10 rows. Three modes: CLASSIC, DIG (clear the rubble) and 40 ROWS. |
| [Block Pack](block-pack/) | A block placing puzzle: fit pieces on a 9×9 board and fill rows and columns to clear them, with hints that find the best spot. |
| [Boom Valley](boom-valley/) | A turn-based artillery duel, against the CPU or with two players, with normal, heavy and triple shots. |
| [Brick Smash](brick-smash/) | Bounce a ball off your paddle to smash every brick, level after level, alone or two players taking turns; catch capsules for a wider paddle, a slower ball or an extra ball. |
| [Calc Chat](calc-chat/) | Not a game: a tiny offline chat helper that does maths, solves equations, differentiates and integrates, converts units and plays small games. On the calculator it has its own screen, where maths is typed like on the calculator itself (roots, powers, fractions and logs with boxes to fill in); on PC it runs in its own window. |
| [Chess](chess/) | Chess with all the rules, against the CPU (3 levels) or with two players, with hints. |
| [Mine Finder](mine-finder/) | Find the mines: open every safe cell on a 9×9, 12×12 or 16×16 board, with 3 hints a game. |
| [Moon Drop](moon-drop/) | Land on the moon: turn the lander and fire its engine to touch down gently on a landing pad, with a fuel gauge and speed readouts that turn red when you're too fast. |
| [Nine Grid](nine-grid/) | A number-place logic puzzle: fill the 9×9 grid so every row, column and box holds 1 to 9, with notes, hints and 3 levels. |
| [Number Slide](number-slide/) | A sliding number puzzle: join matching tiles on a 4×4 grid to reach 2048, with 3 undos a game. |
| [Paddle Ball](paddle-ball/) | The classic bat and ball game, first to 3, 5, 7 or 11, against the CPU (3 levels) or with two players, with spin and a rally counter. |
| [Road Hop](road-hop/) | Hop across busy roads and ride logs over rivers, screen after screen, as the traffic speeds up; grab coins and earn extra lives. |
| [Snake](snake/) | Steer the snake to the apples and grow, at 3 speeds on 4 board sizes, with walls, wrap-around edges or rocks, and gold bonus apples. |
| [Tower Guard](tower-guard/) | Tower defence on 12 full-screen maps: build 6 kinds of tower along the road, upgrade each one down two paths, and stop every wave of enemies getting through. |

Each game's folder has its own README that covers its files, controls and how to play.

## Home screen

[Home](home/) is one home screen for all the games, styled like the calculator's own HOME screen: pick a game's icon (or press its number) and it opens. Press `HOME` in a game (`H` on PC) to pause it and go back, and pick it again to carry on. Scores, settings and Chess saves are kept between visits. Copy `home.py` and `homekey.py` next to the games' calculator files and run `home.py`, or run `python3 home/home_pc.py` on PC. Press `AC` to stop it and go to the Shell; type `R()` in the Shell and press `EXE` to go back to where you were. Press `SHIFT` then `AC` and the screen goes dark at once, as if off (Python can't turn the calculator off itself, so press `SHIFT` `AC` once more from the Shell to really turn it off). Leaving the Python app clears every score, so the home screen's `SETTINGS` key shows a **save code**: type it into a file `homesave.py` once and Home loads your best scores and themes back every time it starts (see [Home](home/#keeping-scores-after-leaving-the-python-app)). You don't have to use it: each game still runs on its own.

`home/keytest.py` shows the code of each key you press, to check keys on a real calculator. (The old Calculator app has been removed: [Calc Chat](calc-chat/) does all its sums.)

## Playing on the calculator

1. Connect the fx-CG100 to your computer with USB and pick the USB flash mode on the calculator.
2. Copy the game's calculator file (for example `pack.py`) onto it, with `gamekit.py` and `gameui.py` from the `home` folder. Every game needs both: they hold the code all the games share, so it's loaded once.
3. Open the **Python** app, pick the file and run it.

Each game spends about a second measuring the calculator's fonts when it starts, so the text sits in the middle of its boxes. Opened from the [home screen](home/), games skip that, and skip compiling the shared files again, so they start quicker.

## Playing on PC

The PC versions need only Python 3 with `tkinter`. Run the game's file ending in `_pc.py`, for example:

```
python3 block-pack/pack_pc.py
```

Only the files ending in `_pc.py` run on a PC. The others (like `home.py` or `pack.py`) are the calculator's files: run one on a PC and it just says which `_pc.py` file to run instead.

On Linux, if you get an error about `tkinter` or `libtk`, install Tk (for example `sudo pacman -S tk` on Arch, `sudo apt install python3-tk` on Debian/Ubuntu).

## Killswitch

Every game has a killswitch: press `×` on the calculator (`X` on PC) and the screen goes black at once, with the game stopped. Press it again and the screen comes back as it was, so you can carry on. It works on every screen: menus, the controls screen and in play. A game only notices it when it reads the keys, so during a short animation (or while the Chess CPU is thinking) it takes effect as soon as that ends.

## Making changes

Each game is one calculator file (for example `pack.py`), and the PC plays that same file. The games share two files in the `home` folder:

- `gamekit.py` (calculator only): measuring the fonts, filling boxes, text widths and `sleep`.
- `gameui.py` (calculator and PC): the colour themes, menus, controls screen, info boxes, key waits, the killswitch, the window frame round a game's menu picture (`frame`) and the key read used in play (`rd`). A game loads it with `from gameui import *` and `use(globals())`, so it uses the game's own colours, layout and keys. A game that needs something different defines its own version after that line.

On PC, `home/plot_pc.py` stands in for the calculator's screen and keys (and for `gamekit.py`) in a `tkinter` window. Each `_pc.py` is short: its window title, which PC key presses which calculator key, and the key names shown on its controls screen. Then it runs the calculator file. So a change to a game only needs making once, in its calculator file.

The calculator files use only built-in modules and are kept under 300 lines.

## Disclaimer

This is an independent hobby project. It isn't affiliated with, endorsed by or connected to Casio, Anthropic, or the makers of any other game or product.

- Casio and fx-CG100 are trademarks of Casio Computer Co., Ltd. They are named here only to say which calculator the games run on.
- Claude is a trademark of Anthropic. Calc Chat is not Claude and doesn't use any AI model; it is a small set of Python rules.
- The games are original code written for this project, in well-known game genres. Any other game names mentioned belong to their owners.
