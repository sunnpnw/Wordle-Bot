"""
Pattern table: stores the colors of every guess against every answer.

How it works:
  1. Load the words from the database                 (load_words)
  2. Find the colors of every guess and answer pair   (build_matrix)
  3. Save the table, so the next start is fast        (load_matrix)

Used by: project.py, benchmark.py, vision/reader.py

AI use: I wrote this code, and Claude (AI) corrected and refined it.
"""
import sqlite3
from pathlib import Path

import numpy as np

from data.build_db import build_db
from solver.feedback import feedback


# Load the allowed guesses and the possible answers from the database as two lists
def load_words(db_path) -> tuple[list[str], list[str]]:
    if not Path(db_path).exists():
        build_db("data/raw/allowed_words.txt", "data/raw/possible_words.txt", db_path)

    db = sqlite3.connect(db_path)
    guesses = [row[0] for row in db.execute("SELECT word FROM words ORDER BY word")]

    # Get the answers
    answers = [row[0] for row in db.execute("SELECT word FROM words WHERE is_answer = 1 ORDER BY word")]
    
    db.close()
    return guesses, answers


# Build a matrix of patterns for each guess and answer
# All available guesses(12,953) x All possible answers(2,309) = 30 million patterns
# Each pattern is a number between 0 and 242
def build_matrix(guesses: list[str], answers: list[str]) -> np.ndarray:
    table = np.zeros((len(guesses), len(answers)), dtype=np.uint8)

    for g, guess in enumerate(guesses):
        for a, answer in enumerate(answers):
            table[g, a] = feedback(guess, answer)

    return table


# Load the saved table, or build and save it the first time
def load_matrix(db_path, matrix_path) -> tuple[np.ndarray, list[str], list[str]]:
    guesses, answers = load_words(db_path)

    if Path(matrix_path).exists():
        table = np.load(matrix_path)
    else:
        table = build_matrix(guesses, answers)
        np.save(matrix_path, table)
    
    return table, guesses, answers
