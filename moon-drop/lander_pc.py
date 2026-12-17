#
# This plays lander.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Moon Drop",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,                                        # HOME: back to the home screen (when opened from it)
              "w": 14, "W": 14, "Up": 14,                                           # engine (menus: up)
              "x": 74, "X": 74,                                                     # killswitch: black screen until X is pressed again
              "a": 23, "A": 23, "Left": 23,                                         # turn
              "d": 25, "D": 25, "Right": 25,
              "s": 34, "S": 34, "Down": 34,                                         # menus: down
              "space": 95, "Return": 95, "KP_Enter": 95,                            # pick
              "Escape": 64, "BackSpace": 64}, combos={(14, 23): 61, (14, 25): 63})  # pause / quit
pcplot.run(os.path.join(_here, "lander.py"), "lander",  # the PC's own key names and help on the controls screen
           KEYS=(("W ^", "engine (hold)"), ("A D < >", "turn the lander"), ("W+A W+D", "engine + turn"),
                ("SPACE", "pick"), ("ESC", "pause / quit")),
           TIPS=("Land upright on a flat pad,", "slow enough: X 2.0, Y 3.0."))
