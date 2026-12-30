"""F512: what our own record says about a new guess. python -m augur.ownguess first size "at least"
Learned from 1,165 written guesses in 177 plans (December 22 to 29, 2026), coded by readers who aren't the author.
Updated December 30, 2026 with 135 newer guesses: said 54% on average, 66% held, so most first chances went up a little.
first = written before any data was seen; exam = fixed after practice, before a final test."""
import sys
TAB = {("exam", "*"): 82, ("first", "*"): 60, ("first", "size", "at least"): 31, ("first", "count", "at least"): 45, ("first", "count"): 64, ("first", "share"): 57, ("first", "direction"): 67, ("first", "exists"): 62, ("first", "model"): 65, ("first", "cause"): 50}
SPREAD = (0.22, 0.67, 0.98, 1.90, 4.05)   # found / guessed for first "at least" guesses: 10th, 25th, 50th, 75th, 90th of 100


def chance(stage, kind="*", bound=""):
    """chance in percent, from the most exact cell with enough cases"""
    return TAB.get((stage, kind, bound)) or TAB.get((stage, kind)) or TAB[(stage, "*")]


if __name__ == "__main__":
    a = sys.argv[1:]; print(chance(*a) if a else TAB)
    if len(a) > 2 and a[2] == "at least": print("to be right 3 times in 4, write two thirds of the number you believe")
