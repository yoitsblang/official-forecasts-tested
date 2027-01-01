"""F512: what our own record says about a new guess. python -m augur.ownguess first size "at least"
Learned from 1,165 written guesses in 177 plans (December 22 to 29, 2026), coded by readers who aren't the author.
Updated December 30, 2026 with 135 newer guesses: said 54% on average, 66% held, so most first chances went up a little.
Updated January 1, 2027 (F707) with 335 guesses of December 30 to January 1: said 57% on average, 56% held, so the level is honest now. What was off: "at most" guesses held 9 times in 10, ranges 45 in 100.
first = written before any data was seen; exam = fixed after practice, before a final test."""
import sys
TAB = {('exam', '*'): 82, ('first', '*'): 57, ('first', 'count'): 56, ('first', 'direction'): 55, ('first', 'exists'): 64, ('first', 'model'): 55, ('first', 'share'): 58, ('first', 'size'): 51, ('first', '*', 'at least'): 50, ('first', 'count', 'at least'): 51, ('first', 'exists', 'at least'): 55, ('first', 'model', 'at least'): 44, ('first', 'share', 'at least'): 55, ('first', 'size', 'at least'): 44, ('first', '*', 'at most'): 76, ('first', 'share', 'at most'): 81, ('first', 'size', 'at most'): 76, ('first', '*', 'range'): 53, ('first', 'count', 'range'): 56, ('first', 'share', 'range'): 47}
SPREAD = (0.22, 0.67, 0.98, 1.90, 4.05)   # found / guessed for first "at least" guesses: 10th, 25th, 50th, 75th, 90th of 100


def chance(stage, kind="*", bound=""):
    """chance in percent, from the most exact cell with enough cases"""
    return TAB.get((stage, kind, bound)) or TAB.get((stage, "*", bound)) or TAB.get((stage, kind)) or TAB[(stage, "*")]


if __name__ == "__main__":
    a = sys.argv[1:]; print(chance(*a) if a else TAB)
    if len(a) > 2 and a[2] == "at least": print("to be right 3 times in 4, write two thirds of the number you believe")
