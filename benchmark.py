"""
Benchmark: plays every possible answer and counts how many guesses it takes.

How it works:
  1. Load the words and the pattern table        (solver/matrix.py)
  2. Pick the best guess for the answers left    (best_guess)
  3. Play one game until all 5 tiles are green   (play)
  4. Repeat for all 2,309 answers                (run_all)
  5. Print the average and the results           (print_report)

Run: python benchmark.py

AI use: This code was drafted by me and written by Claude (AI).
"""
import time

from solver.matrix import load_matrix
from solver.ranker import filter_candidates, rank_guesses


# Pick the best guess, and remember it so the same position is never ranked twice
def best_guess(candidates, guesses, answers, table, memo):
    if len(candidates) == 1:
        return guesses.index(answers[candidates[0]])
    key = tuple(candidates)
    if key not in memo:
        score, winnable, guess = rank_guesses(candidates, guesses, answers, table, n=1)[0]
        memo[key] = guesses.index(guess)
    return memo[key]


# Play one game and return how many guesses it took
def play(secret, guesses, answers, table, memo):
    candidates = list(range(len(answers)))
    turns = 0
    while True:
        g = best_guess(candidates, guesses, answers, table, memo)
        turns += 1
        pattern = table[g, secret]
        # Stop if it's all green, otherwise narrow the candidates
        if pattern == 242:
            return turns
        candidates = filter_candidates(candidates, g, pattern, table)


# Play one game for every possible answer
def run_all(guesses, answers, table):
    memo = {}
    return [play(a, guesses, answers, table, memo) for a in range(len(answers))]


# Print the average, a bar for each number of guesses, and the lost words
def print_report(turns, answers, seconds):
    print(f"Played {len(turns)} games in {seconds:.0f} seconds")
    print(f"Average: {sum(turns) / len(turns):.4f} guesses")
    for n in range(1, 7):
        count = turns.count(n)
        print(f"{n}: {count:5}  {'#' * round(50 * count / len(turns))}")
    lost = [answers[a] for a, t in enumerate(turns) if t > 6]
    print(f"Lost (more than 6): {len(lost)}", ", ".join(lost))


# Load the table, play every game and print the report
def main():
    print("Loading the word lists and the pattern table...")
    table, guesses, answers = load_matrix("data/words.db", "data/patterns.npy")
    start = time.time()
    turns = run_all(guesses, answers, table)
    print_report(turns, answers, time.time() - start)


if __name__ == "__main__":
    main()
