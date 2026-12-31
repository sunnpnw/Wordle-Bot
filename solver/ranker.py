"""
Ranker: finds the guesses that give the most information.

How it works:
  1. Keep only the answers that fit the colors   (filter_candidates)
  2. Score a guess by its expected bits          (expected_bits)
  3. Sort every guess and return the best 5      (rank_guesses)

Used by: project.py, benchmark.py

AI use: I wrote this code, and Claude (AI) corrected and refined it.
"""
import numpy as np

# Selected candidates with the same pattern number as guess from the matrix table
def filter_candidates(candidates, g, pattern, table):
    kept = []
    for a in candidates:
        if table[g, a] == pattern:
            kept.append(a)
    return kept

# Calculate the probability of each pattern for a guess and expected bits
# Expected bits is the sum of p*log2(1/p) for each pattern
def expected_bits(g, candidates, table):
    patterns = table[g, candidates]
    counts = np.bincount(patterns, minlength=243)
    p = counts[counts > 0] / len(candidates)

    expected_bits = np.sum(p * np.log2(1/p))
    return expected_bits

# Return a list of top 5 guesses based on expected bits and whether they are winnable
def rank_guesses(candidates, guesses, answers, table, n=5):
    scores = []
    left = {answers[a] for a in candidates}
    for g, guess in enumerate(guesses):
        score = round(expected_bits(g, candidates, table), 6)
        winnable = guess in left
        scores.append((score, winnable, guess))
    scores.sort(reverse=True)
    return scores[:n]

