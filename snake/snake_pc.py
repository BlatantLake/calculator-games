# SNAKE - steer the snake to the apples and grow (PC version, needs only Python + tkinter)
# Run:  python3 snake_pc.py
# W/A/S/D or the arrow keys: steer
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
# X: killswitch: the screen goes black at once, until you press X again
#
# This plays snake.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Snake",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,              # HOME: back to the home screen (when opened from it)
              "w": 14, "W": 14, "Up": 14,                 # steer (menus: up / down)
              "x": 74, "X": 74,                           # killswitch: black screen until X is pressed again
              "s": 34, "S": 34, "Down": 34,
              "a": 23, "A": 23, "Left": 23,
              "d": 25, "D": 25, "Right": 25,
              "space": 24, "Return": 95, "KP_Enter": 95,  # pick (SPACE is OK)
              "Escape": 64, "BackSpace": 64})             # pause / quit
pcplot.run(os.path.join(_here, "snake.py"), "snake",  # the PC's own key names and help on the controls screen
           KEYS=(("W A S D", "steer"), ("ARROWS", "steer"), ("ESC", "pause / quit")),
           TIPS=("Eat apples to grow. Gold ones:", "+3, but they don't stay long!"))
