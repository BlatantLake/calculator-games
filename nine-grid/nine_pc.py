# NINE GRID - a number-place logic puzzle (PC version, needs only Python + tkinter)
# Run:  python3 nine_pc.py
# ARROWS or WASD: move the cursor
# 1-9: write a digit (or a note, in notes mode)   0 or DELETE: clear the cell
# N or SHIFT: notes on / off   ENTER or SPACE twice: hint (fills the cell in; 3 a puzzle)
# ESC or BACKSPACE: pause menu (check on/off, themes, quit), in the main menu: quit
# X: killswitch: the screen goes black at once, until you press X again
#
# This plays nine.py, the calculator file, in a window: home/plot_pc.py stands in for the calculator's screen and keys
# (and for gamekit.py), so the PC runs exactly the calculator's game. Only the keys and the help text below are the PC's own.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_here, os.path.join(_here, "..", "home")]
import plot_pc as pcplot
pcplot.start("Nine Grid",  # PC key -> calculator key code used by the game
             {"h": 12, "H": 12, "Home": 12,                  # HOME: back to the home screen (when opened from it)
              "Left": 23, "Right": 25, "Up": 14, "Down": 34,
              "x": 74, "X": 74,                               # killswitch: black screen until X is pressed again
              "a": 23, "d": 25, "w": 14, "s": 34, "A": 23, "D": 25, "W": 14, "S": 34,
              "1": 81, "2": 82, "3": 83, "4": 71, "5": 72, "6": 73, "7": 61, "8": 62, "9": 63,
              "KP_1": 81, "KP_2": 82, "KP_3": 83, "KP_4": 71, "KP_5": 72, "KP_6": 73, "KP_7": 61, "KP_8": 62, "KP_9": 63,
              "0": 91, "KP_0": 91, "Delete": 91,             # clear the cell
              "n": 31, "N": 31, "Shift_L": 31, "Shift_R": 31,  # notes on / off
              "space": 95, "Return": 95, "KP_Enter": 95,      # hint (twice); menus: pick
              "Escape": 64, "BackSpace": 64}, release=30)
pcplot.run(os.path.join(_here, "nine.py"), "nine",  # the PC's own key names and help on the controls screen
           KEYS=(("ARROWS WASD", "move"), ("1-9 0", "write / clear"), ("N SHIFT", "notes on / off"), ("ENTER", "hint (twice)"), ("ESC", "pause / quit")),
           TIPS=("Each row, column and box", "holds 1 to 9 once each."),
           REP=(6, 1))
