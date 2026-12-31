"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
import sqlite3
from pathlib import Path

from data.build_db import build_db

RAW = Path(__file__).parent.parent / "data" / "raw"


def stored_rows(db_path):
    db = sqlite3.connect(db_path)
    rows = db.execute("SELECT word, is_answer FROM words ORDER BY word").fetchall()
    db.close()
    return rows


def small_db(tmp_path):
    (tmp_path / "allowed.txt").write_text("crane\naback\nzymic\n")
    (tmp_path / "answers.txt").write_text("crane\n")
    db_path = tmp_path / "words.db"
    build_db(tmp_path / "allowed.txt", tmp_path / "answers.txt", db_path)
    return db_path


def test_every_allowed_word_is_stored(tmp_path):
    assert stored_rows(small_db(tmp_path)) == [
        ("aback", 0),
        ("crane", 1),
        ("zymic", 0),
    ]


def test_building_again_replaces_the_table(tmp_path):
    db_path = small_db(tmp_path)
    build_db(tmp_path / "allowed.txt", tmp_path / "answers.txt", db_path)
    assert len(stored_rows(db_path)) == 3


def test_real_word_lists(tmp_path):
    db_path = tmp_path / "words.db"
    build_db(RAW / "allowed_words.txt", RAW / "possible_words.txt", db_path)
    rows = stored_rows(db_path)
    assert len(rows) == 12953
    assert sum(is_answer for _, is_answer in rows) == 2309
