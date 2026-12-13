# Calculator Games

Games written in Python for the **Casio fx-CG100** graphing calculator. Most also have a PC version.

## Games

| Game | Description |
|---|---|
| [Block Pack](block-pack/) | A block placing puzzle: fit pieces on a 9×9 board and fill rows and columns to clear them. |
| [Boom Valley](boom-valley/) | A turn-based artillery duel, against the CPU or with two players.|
| [Brick Smash](brick-smash/) | Bounce a ball off your paddle to smash every brick, level after level, alone or two players taking turns. |
| [Calc Chat](calc-chat/) | Not a game: a tiny offline chat helper that does maths, solves equations, converts units and plays small games. It runs in the calculator's Shell, and in its own window on PC. |
| [Chess](chess/) | Chess with all the rules, against the CPU (3 levels) or with two players. |
| [Mine Finder](mine-finder/) | Find the mines: open every safe cell on a 9×9, 12×12 or 16×16 board. |
| [Moon Drop](moon-drop/) | Land on the moon: turn the lander and fire its engine to touch down gently on a landing pad. |
| [Number Slide](number-slide/) | A sliding number puzzle: join matching tiles on a 4×4 grid to reach 2048. |
| [Paddle Ball](paddle-ball/) | The classic bat and ball game, first to 7, against the CPU (3 levels) or with two players. |
| [Snake](snake/) | Steer the snake to the apples and grow, at 3 speeds on 4 board sizes, with walls or wrap-around edges. |

Each game's folder has its own README that covers its files, controls and how to play.

## Home screen

[Home](home/) is one home screen for all the games, styled like the calculator's own HOME screen: pick a game's icon (or press its number) and it opens. Press `HOME` in a game (`H` on PC) to pause it and go back, and pick it again to carry on. Scores, settings and Chess saves are kept between visits. Copy `home.py` and `homekey.py` next to the games' calculator files and run `home.py`, or run `python3 home/home_pc.py` on PC. Press `AC` to stop it and go to the Shell (then you can turn the calculator off); type `R()` in the Shell and press `EXE` to go back to where you were. You don't have to use it: each game still runs on its own.

`home/keytest.py` shows the code of each key you press, to check keys on a real calculator. (The old Calculator app has been removed: [Calc Chat](calc-chat/) does all its sums.)

## Playing on the calculator

1. Connect the fx-CG100 to your computer with USB and pick the USB flash mode on the calculator.
2. Copy the game's calculator file (for example `pack.py`) onto it, with `gamekit.py` from the `home` folder. Every game needs `gamekit.py`: it holds the code all the games share, so it's loaded once.
3. Open the **Python** app, pick the file and run it.

Each game spends about a second measuring the calculator's fonts when it starts, so the text sits in the middle of its boxes. Opened from the [home screen](home/), games skip that, and skip compiling `gamekit.py` again, so they start quicker.

## Playing on PC

The PC versions need only Python 3 with `tkinter`. Run the game's file ending in `_pc.py`, for example:

```
python3 block-pack/pack_pc.py
```

On Linux, if you get an error about `tkinter` or `libtk`, install Tk (for example `sudo pacman -S tk` on Arch, `sudo apt install python3-tk` on Debian/Ubuntu).

## Killswitch

Every game has a killswitch: press `×` on the calculator (`X` on PC) and the screen goes black at once, with the game stopped. Press it again and the screen comes back as it was, so you can carry on. It works on every screen: menus, the controls screen and in play. A game only notices it when it reads the keys, so during a short animation (or while the Chess CPU is thinking) it takes effect as soon as that ends.

## Making changes

Each `_pc.py` file is the calculator game with a section at the top that copies the calculator's drawing and key functions (`casioplot`) into a `tkinter` window. Everything below the comment line containing `game (same as` matches the calculator file. Only the help text and key names above that line are different, because the PC uses different keys. Apply game changes to **both** files.

The calculator files use only built-in modules and are kept under 300 lines.

## Disclaimer

This is an independent hobby project. It isn't affiliated with, endorsed by or connected to Casio, Anthropic, or the makers of any other game or product.

- Casio and fx-CG100 are trademarks of Casio Computer Co., Ltd. They are named here only to say which calculator the games run on.
- Claude is a trademark of Anthropic. Calc Chat is not Claude and doesn't use any AI model; it is a small set of Python rules.
- The games are original code written for this project, in well-known game genres. Any other game names mentioned belong to their owners.
