# BLOCK FALL - stack the falling blocks and clear rows (PC version, needs only Python + tkinter)
# Run:  python3 fall_pc.py
# A/D or the arrow keys: move   W or Up: turn   S or Down: drop faster   SPACE: drop   C or SHIFT: hold
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, ENTER to pick
# X: killswitch: the screen goes black at once, until you press X again
#
# This plays fall.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Block Fall",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,              # HOME: back to the home screen (when opened from it)
              "w": 14, "W": 14, "Up": 14,                 # turn (menus: up)
              "x": 74, "X": 74,                           # killswitch: black screen until X is pressed again
              "s": 34, "S": 34, "Down": 34,               # drop faster (menus: down)
              "a": 23, "A": 23, "Left": 23,               # move
              "d": 25, "D": 25, "Right": 25,
              "space": 95, "Return": 95, "KP_Enter": 95,  # drop (menus: pick)
              "c": 31, "C": 31, "Shift_L": 31, "Shift_R": 31,  # hold
              "Escape": 64, "BackSpace": 64})             # pause / quit
pcplot.run(os.path.join(_here, "fall.py"), "fall",  # the PC's own key names and help on the controls screen
           KEYS=(("A D < >", "move"), ("W ^", "turn"), ("S v SPACE", "faster / drop"), ("C SHIFT", "hold"), ("ESC", "pause / quit")),
           TIPS=("Full rows clear. Clear again", "with the next piece: combo!"))
