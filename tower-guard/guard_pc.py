# TOWER GUARD - build towers along the road and stop the enemies getting through (PC version, needs only Python + tkinter)
# Run:  python3 guard_pc.py
# W/A/S/D or the arrow keys: move the cursor
# SPACE: build a tower here, or upgrade / sell the tower here
# 1-6: build that tower here at once
# ENTER: send the next wave; while a wave is on, change the speed (> >> >>>)
# ESC or BACKSPACE: pause menu (auto waves, themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
# X: killswitch: the screen goes black at once, until you press X again
#
# This plays guard.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Tower Guard",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,              # HOME: back to the home screen (when opened from it)
              "w": 14, "W": 14, "Up": 14,                 # cursor (menus: up / down)
              "x": 74, "X": 74,                           # killswitch: black screen until X is pressed again
              "s": 34, "S": 34, "Down": 34,
              "a": 23, "A": 23, "Left": 23,
              "d": 25, "D": 25, "Right": 25,
              "space": 24,                                # OK: build / upgrade (menus: pick)
              "Return": 95, "KP_Enter": 95,               # EXE: send the next wave / speed (menus: pick)
              "1": 81, "2": 82, "3": 83, "4": 71, "5": 72, "6": 73,  # build tower 1-6 (the calculator's 1-6 keys)
              "KP_1": 81, "KP_2": 82, "KP_3": 83, "KP_4": 71, "KP_5": 72, "KP_6": 73,
              "Escape": 64, "BackSpace": 64})             # pause / quit
pcplot.run(os.path.join(_here, "guard.py"), "guard",  # the PC's own key names and help on the controls screen
           KEYS=(("W A S D", "move"), ("SPACE", "build / upgrade"), ("1 - 6", "build that tower"), ("ENTER", "send wave / speed"), ("ESC", "pause / quit")),
           FR=0.02)
