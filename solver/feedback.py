"""
Feedback: gives the Wordle colors of a guess against an answer.

How it works:
  1. Mark the green letters                     (feedback)
  2. Mark the yellow letters                    (feedback)
  3. Pack the 5 colors into one number, 0-242   (to_pattern)

Used by: solver/matrix.py, vision/reader.py

AI use: I wrote this code, and Claude (AI) corrected and refined it.
"""
from collections import Counter

GREY, YELLOW, GREEN = 0, 1, 2

# feedback() works in two passes:
#   1. Greens: letters in the right spot. Other answer letters go in `unused`.
#   2. Yellows: left to right, a letter turns yellow only while `unused` still
#      has a copy of it, and each yellow uses one up (SPEED vs ABIDE: one E).
def feedback(guess: str, answer: str) -> int:
    colors = [GREY] * 5
    unused = Counter()

    # Pass 1: Greens
    for i in range(5):
        if guess[i] == answer[i]:
            colors[i] = GREEN
        else:
            # Save the answer letters that are not green for the second pass
            unused[answer[i]] += 1

    # Pass 2: Yellows
    for i in range(5):
        if colors[i] == GREEN:
            continue
        if unused[guess[i]] > 0:
            colors[i] = YELLOW
            unused[guess[i]] -= 1

    return to_pattern(colors)
    

# to_pattern() packs the 5 colors into one number, 0-242, with place values 1, 3, 9, 27, 81
# e.g. feedback("crane", "react") -> 1 1 2 0 1 -> 1*1 + 1*3 + 2*9 + 0*27 + 1*81 -> 103.
def to_pattern(colors) -> int:
    total = 0
    for i, c in enumerate(colors):
        total += int(c) * 3**i
    return total
