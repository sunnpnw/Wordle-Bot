"""
Wordle Assistant: reads the Wordle board on the screen and suggests the next guess.

How it works:
  1. Load the words and the pattern table       (solver/matrix.py)
  2. Read the finished rows every second        (vision/)
  3. Remove the answers that don't fit          (solver/ranker.py)
  4. Suggest the 5 guesses with the most bits   (solver/ranker.py)
  5. Repeat steps 2-4 until one answer is left

Run: python project.py

AI use: I wrote this code, and Claude Code (AI) corrected and refined it,
except the main loop in live_mode(), which was written mostly by AI (marked with a comment there).
"""
import sys
import time

from solver.matrix import load_matrix
from solver.ranker import filter_candidates, rank_guesses
from vision.letters import TEMPLATES, load_templates
from vision.reader import finished_rows
from vision.screen import grab, select_region
from vision.tiles import EMOJI, split_tiles


# Load the pattern table and all the words once, when the program starts
# The first run can take about 1 to 1.5 minutes, because it has to build the table
def main():
    print("Loading the word lists and the pattern table...")
    table, guesses, answers = load_matrix("data/words.db", "data/patterns.npy")
    live_mode(table, guesses, answers)


# Read the board every second and suggest the next guess until one answer is left
def live_mode(table, guesses, answers):
    template_sets = load_templates(TEMPLATES)
    # Validate that one template set has all 26 letters
    if not any(len(templates) == 26 for templates in template_sets.values()):
        print("The letter pictures are missing. Run: python -m vision.letters wordle")
        return

    print("Drag a box over the Wordle board.")
    box = select_region()
    # Validate that a box was selected
    if box is None:
        print("No box selected.")
        return

    # Wordle accepts about 13,000 words (allowed), but only 2,309 can be the answer (candidates)
    # e.g. "cwtch" is allowed but never the answer, "smile" can be the answer
    allowed = set(guesses)
    candidates = list(range(len(answers)))
    used = 0  # rows already used
    problem = None  # misread word already warned about
    last_read = None  # what was read one second ago

    # Initial suggestion before the loop starts
    show_best_guesses(candidates, guesses, answers, table)
    print("Watching the board. Press Ctrl+C to stop.")

    # Main loop: read the board every second until one answer is left
    # This part was written and refined mostly by AI (Claude)
    try:
        while len(candidates) > 1:
            time.sleep(1)
            picture = grab(box)
            rows = finished_rows(split_tiles(picture), template_sets, allowed)
            # Wait for the same reading twice, because the tiles may still be flipping
            if rows != last_read:
                last_read = rows
                continue
            new_rows = rows[used:]
            changed = False
            for word, pattern in new_rows:
                # Skip a misread word and warn only once
                if word not in allowed:
                    if word != problem:
                        print(f'Read "{word.upper()}", which is not an allowed word. Is the box over the whole board?')
                        problem = word
                    break
                # Keep only the answers that would give the same colors
                candidates = filter_candidates(candidates, guesses.index(word), pattern, table)
                used += 1
                changed = True
                left = [answers[a] for a in candidates]
                more = " ..." if len(left) > 10 else ""
                print("Read", word.upper(), "".join(EMOJI[pattern // 3**i % 3] for i in range(5)))
                print(f"{len(left)} possible:", ", ".join(left[:10]) + more)
            if changed and len(candidates) > 1:
                show_best_guesses(candidates, guesses, answers, table)
                
    except KeyboardInterrupt:
        print("Stopped.")
        return

    # 1 left: that is the answer
    # 0 left: a row was misread, so save the picture as data/board.png for auditing
    if candidates:
        print("The answer is", answers[candidates[0]].upper())
    else:
        print("No answer fits those rows.")
        picture.save("data/board.png")
        print("(The picture I read is saved in data/board.png)")


# Print the 5 best next guesses
def show_best_guesses(candidates, guesses, answers, table):
    best = rank_guesses(candidates, guesses, answers, table)
    print("Best next guesses:")
    for i, (score, winnable, guess) in enumerate(best, start=1):
        print(f"{i}. {guess} (Expected_Bits: {score:.4f}, Winnable?: {'Yes' if winnable else 'No'})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
