"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
from boards import draw_board, make_templates

import project
from solver.matrix import build_matrix

GUESSES = ["aahed", "crane", "slate", "pious", "cloth"]
ANSWERS = ["aback", "crane", "react", "trace", "slate", "stale", "plant", "cater"]


def flat(text):
    return " ".join(text.split())


def test_show_best_guesses_prints_the_top_5(capsys):
    table = build_matrix(GUESSES, ANSWERS)
    project.show_best_guesses(list(range(8)), GUESSES, ANSWERS, table)
    assert flat(capsys.readouterr().out) == flat("""
        Best next guesses:
        1. slate (Expected_Bits: 3.0000, Winnable?: Yes)
        2. crane (Expected_Bits: 2.7500, Winnable?: Yes)
        3. cloth (Expected_Bits: 2.7500, Winnable?: No)
        4. aahed (Expected_Bits: 1.5488, Winnable?: No)
        5. pious (Expected_Bits: 1.2988, Winnable?: No)
    """)


def watch(monkeypatch, capsys, boards, templates=None, box=(0, 0, 220, 264)):
    table = build_matrix(GUESSES, ANSWERS)
    monkeypatch.setattr(project, "load_matrix", lambda *paths: (table, GUESSES, ANSWERS))
    monkeypatch.setattr(project, "load_templates", lambda folder: {"test": make_templates(38)} if templates is None else templates)
    monkeypatch.setattr(project, "select_region", lambda: box)
    shown = iter(boards)

    def fake_grab(box):
        board = next(shown, None)
        if board is None:
            raise KeyboardInterrupt
        return board

    monkeypatch.setattr(project, "grab", fake_grab)
    monkeypatch.setattr(project.time, "sleep", lambda seconds: None)
    project.main()
    return capsys.readouterr().out


AAHED = ("aahed", [1, 0, 0, 1, 0])
CLOTH = ("cloth", [1, 0, 0, 1, 0])
CRANE_FOR_TRACE = ("crane", [1, 2, 2, 0, 2])
CRANE_FOR_REACT = ("crane", [1, 1, 2, 0, 1])


def steady(*rows_on_each_board):
    return [draw_board(rows) for rows in rows_on_each_board for _ in range(2)]


def test_live_one_row_finds_react(monkeypatch, capsys):
    out = watch(monkeypatch, capsys, steady([], [CRANE_FOR_REACT]))
    assert "Read CRANE 🟨🟨🟩⬛🟨" in out
    assert "The answer is REACT" in out


def test_live_three_rows_find_trace(monkeypatch, capsys):
    out = flat(watch(monkeypatch, capsys, steady([AAHED], [AAHED, CLOTH], [AAHED, CLOTH, CRANE_FOR_TRACE])))
    assert "Read AAHED 🟨⬛⬛🟨⬛ 5 possible: crane, react, trace, slate, stale Best next guesses: 1. slate (Expected_Bits: 2.3219, Winnable?: Yes)" in out
    assert "2 possible: react, trace Best next guesses: 1. slate (Expected_Bits: 1.0000, Winnable?: No) 2. crane (Expected_Bits: 1.0000, Winnable?: No)" in out
    assert "The answer is TRACE" in out
    assert out.count("Best next guesses:") == 3


def test_live_uses_each_row_once(monkeypatch, capsys):
    boards = steady([AAHED], [AAHED], [AAHED, CLOTH], [AAHED, CLOTH], [AAHED, CLOTH, CRANE_FOR_TRACE])
    out = watch(monkeypatch, capsys, boards)
    assert out.count("Read AAHED") == 1
    assert out.count("Read CLOTH") == 1
    assert "The answer is TRACE" in out


def test_live_warns_once_about_a_word_it_cannot_use(monkeypatch, capsys):
    misread = [("zzzzz", [0, 0, 0, 0, 0])]
    out = watch(monkeypatch, capsys, steady(misread, misread, [CRANE_FOR_REACT]))
    assert out.count('Read "ZZZZZ", which is not an allowed word') == 1
    assert "The answer is REACT" in out


def test_live_ignores_a_board_read_only_once(monkeypatch, capsys):
    mid_flip = draw_board([("crane", [1, 1, 2, 0, 2])])
    out = watch(monkeypatch, capsys, [mid_flip] + steady([CRANE_FOR_REACT]))
    assert out.count("Read CRANE") == 1
    assert "Read CRANE 🟨🟨🟩⬛🟨" in out
    assert "The answer is REACT" in out


def test_live_stops_with_ctrl_c(monkeypatch, capsys):
    out = watch(monkeypatch, capsys, [draw_board([])])
    assert "Stopped." in out
    assert "The answer is" not in out


def test_live_needs_the_letter_pictures(monkeypatch, capsys):
    out = watch(monkeypatch, capsys, [], templates={})
    assert "The letter pictures are missing" in out
    assert "Best next guesses" not in out


def test_live_without_a_box(monkeypatch, capsys):
    out = watch(monkeypatch, capsys, [], box=None)
    assert "No box selected." in out


def test_live_says_when_nothing_fits_and_keeps_the_picture(monkeypatch, capsys, tmp_path):
    (tmp_path / "data").mkdir()
    monkeypatch.chdir(tmp_path)
    out = watch(monkeypatch, capsys, steady([("crane", [0, 0, 0, 0, 0])]))
    assert "No answer fits" in out
    assert (tmp_path / "data" / "board.png").exists()
