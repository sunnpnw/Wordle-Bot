"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
import numpy as np

from data.build_db import build_db
from solver.matrix import build_matrix, load_matrix, load_words

GUESSES = ["aahed", "crane", "slate"]
ANSWERS = ["aback", "crane", "react", "trace"]


def small_db(tmp_path):
    (tmp_path / "allowed.txt").write_text("crane\naback\nzymic\nreact\n")
    (tmp_path / "answers.txt").write_text("react\ncrane\n")
    db_path = tmp_path / "words.db"
    build_db(tmp_path / "allowed.txt", tmp_path / "answers.txt", db_path)
    return db_path


def test_guesses_are_every_word_in_order(tmp_path):
    guesses, _ = load_words(small_db(tmp_path))
    assert guesses == ["aback", "crane", "react", "zymic"]


def test_answers_are_only_the_answers_in_order(tmp_path):
    _, answers = load_words(small_db(tmp_path))
    assert answers == ["crane", "react"]


def test_missing_db_is_built_first(tmp_path):
    db_path = tmp_path / "words.db"
    guesses, answers = load_words(db_path)
    assert db_path.exists()
    assert len(guesses) == 12953
    assert len(answers) == 2309


def test_matrix_has_one_row_per_guess_and_one_column_per_answer():
    table = build_matrix(GUESSES, ANSWERS)
    assert table.shape == (3, 4)
    assert table.dtype == np.uint8


def test_matrix_cells_are_feedback_patterns():
    table = build_matrix(GUESSES, ANSWERS)
    assert table.tolist() == [
        [5, 28, 28, 28],
        [19, 242, 103, 187],
        [18, 180, 126, 207],
    ]


def test_load_matrix_builds_and_saves_the_first_time(tmp_path):
    matrix_path = tmp_path / "patterns.npy"
    table, guesses, answers = load_matrix(small_db(tmp_path), matrix_path)
    assert matrix_path.exists()
    assert table.tolist() == build_matrix(guesses, answers).tolist()


def test_load_matrix_loads_the_saved_file_after_that(tmp_path):
    db_path = small_db(tmp_path)
    matrix_path = tmp_path / "patterns.npy"
    saved = np.full((4, 2), 7, dtype=np.uint8)
    np.save(matrix_path, saved)
    table, _, _ = load_matrix(db_path, matrix_path)
    assert table.tolist() == saved.tolist()
