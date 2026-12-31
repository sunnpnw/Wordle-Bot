"""
Word database: turns the two word lists into one SQLite database.

How it works:
  1. Read the allowed words and the answers                (read_words)
  2. Mark each word: 1 if it can be the answer, 0 if not   (build_db)
  3. Save every word in data/words.db                      (build_db)

Run: python data/build_db.py

AI use: This code was written mostly by Claude (AI), including the read_words and build_db functions,
except building the rows, which I wrote.
"""
import sqlite3


# Read a word list file, one word per line, and skip the empty lines
def read_words(path) -> list[str]:
    with open(path) as file:
        return [line.strip() for line in file if line.strip()]


# Save every allowed word in the database and mark the ones that can be the answer
def build_db(allowed_file, answers_file, db_path) -> None:
    allowed = read_words(allowed_file)
    answers = set(read_words(answers_file))

    # Build the rows
    rows = []
    for word in allowed:
        is_answer = 1 if word in answers else 0
        rows.append((word, is_answer))

    db = sqlite3.connect(db_path)
    db.execute("DROP TABLE IF EXISTS words")
    db.execute("CREATE TABLE words (word TEXT PRIMARY KEY, is_answer INTEGER NOT NULL)")
    db.executemany("INSERT INTO words (word, is_answer) VALUES (?, ?)", rows)
    db.commit()
    db.close()


if __name__ == "__main__":
    build_db("data/raw/allowed_words.txt", "data/raw/possible_words.txt", "data/words.db")
