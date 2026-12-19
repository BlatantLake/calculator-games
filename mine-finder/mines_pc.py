# MINE FINDER - mine finding puzzle (PC version, needs only Python + tkinter)
# Run:  python3 mines_pc.py
# ARROWS or WASD: move the cursor
# SPACE or ENTER: open a cell, choose in menus
# Z: hint (the cursor jumps to a safe cell; 3 a game)
# F, Q, E or TAB: flag a cell
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# X: killswitch: the screen goes black at once, until you press X again
#
# This plays mines.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Mine Finder",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,                                    # HOME: back to the home screen (when opened from it)
              "Left": 23, "Right": 25, "Up": 14, "Down": 34,
              "x": 74, "X": 74,                                                 # killswitch: black screen until X is pressed again
              "a": 23, "d": 25, "w": 14, "s": 34,
              "A": 23, "D": 25, "W": 14, "S": 34,
              "q": 13, "e": 15, "Q": 13, "E": 15, "Tab": 15, "f": 13, "F": 13,
              "space": 95, "Return": 95, "KP_Enter": 95,
              "z": 91, "Z": 91, "0": 91,                      # hint
              "Escape": 64, "BackSpace": 64}, release=30)
pcplot.run(os.path.join(_here, "mines.py"), "mines",  # the PC's own key names and help on the controls screen
           KEYS=(("ARROWS WASD", "move cursor"), ("SPACE", "open cell"), ("F Q E", "flag mine"),
                ("Z", "hint (3 a game)"), ("ESC", "pause / quit")),
           TIPS=("A number counts the mines", "in the 8 cells around it."),
           REP=(6, 1))
