#
# This plays paddle.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Paddle Ball",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,              # HOME: back to the home screen (when opened from it)
              "w": 14, "W": 14, "Up": 14,                 # paddle up (menus: up)
              "x": 74, "X": 74,                           # killswitch: black screen until X is pressed again
              "s": 34, "S": 34, "Down": 34,               # paddle down (menus: down)
              "i": 36, "I": 36, "k": 95, "K": 95,         # 2 players: P2 (calculator TOOLS and EXE)
              "space": 24, "Return": 95, "KP_Enter": 95,  # pick (SPACE is OK)
              "Escape": 64, "BackSpace": 64})             # pause / quit
pcplot.run(os.path.join(_here, "paddle.py"), "paddle",  # the PC's own key names and help on the controls screen
           KEYS=(("W S ^ v", "move paddle"), ("W S", "2P: left paddle"), ("I K", "2P: right paddle"),
                ("ESC", "pause / quit")),
           TIPS=("Where the ball hits sets its angle;", "a moving paddle adds spin."))
