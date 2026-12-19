#
# This plays bricks.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Brick Smash",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,              # HOME: back to the home screen (when opened from it)
              "w": 14, "W": 14, "Up": 14,                 # launch (menus: up)
              "x": 74, "X": 74,                           # killswitch: black screen until X is pressed again
              "a": 23, "A": 23, "Left": 23,               # paddle
              "d": 25, "D": 25, "Right": 25,
              "s": 34, "S": 34, "Down": 34,               # menus: down
              "space": 95, "Return": 95, "KP_Enter": 95,  # pick
              "Escape": 64, "BackSpace": 64})             # pause / quit
pcplot.run(os.path.join(_here, "bricks.py"), "bricks",  # the PC's own key names and help on the controls screen
           KEYS=(("A D < >", "move paddle"), ("SPACE W ^", "launch ball"), ("SPACE", "pick"),
                ("ESC", "pause / quit")),
           TIPS=("Catch capsules: W wide paddle,", "S slower ball, + one more ball."))
