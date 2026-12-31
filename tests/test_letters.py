"""
Test cases written by Claude (an AI tool by Anthropic), cited as the
CS50x final project rules require.
"""
import numpy as np
import pytest
from boards import draw_board, draw_tile, make_templates

import vision.letters as letters
from vision.letters import LETTERS, closest_letter, letter_groups, letter_mask, load_templates, save_template

TEMPLATES = make_templates(38)


def test_letter_groups_are_groups_of_5():
    assert letter_groups() == ["abcde", "fghij", "klmno", "pqrst", "uvwxy", "z"]


@pytest.mark.parametrize("color", [None, 0, 1, 2])
def test_a_tile_without_a_letter_has_no_mask(color):
    assert letter_mask(draw_tile(None, color, 38)) is None
    assert closest_letter(draw_tile(None, color, 38), TEMPLATES) == (None, None)


@pytest.mark.parametrize("color", [None, 0, 1, 2])
def test_reads_every_letter_on_every_color(color):
    read = "".join(closest_letter(draw_tile(letter, color, 38), TEMPLATES)[0] for letter in LETTERS)
    assert read == LETTERS


def test_reads_letters_a_little_bigger_or_smaller():
    templates = make_templates(60)
    for size in (54, 66):
        assert "".join(closest_letter(draw_tile(letter, 2, size), templates)[0] for letter in LETTERS) == LETTERS


def save_set(folder, templates):
    folder.mkdir(parents=True)
    for letter, picture in templates.items():
        save_template(picture, folder / f"{letter}.png")


def test_save_then_load_gives_the_same_templates(tmp_path):
    save_set(tmp_path / "light", TEMPLATES)
    loaded = load_templates(tmp_path)
    assert list(loaded) == ["light"]
    assert sorted(loaded["light"]) == list(LETTERS)
    assert all(np.allclose(loaded["light"][letter], TEMPLATES[letter], atol=0.01) for letter in LETTERS)


def test_every_set_in_the_folder_is_loaded_separately(tmp_path):
    save_set(tmp_path / "small", make_templates(38))
    save_set(tmp_path / "big", make_templates(80))
    loaded = load_templates(tmp_path)
    assert list(loaded) == ["big", "small"]
    assert all(len(templates) == 26 for templates in loaded.values())


def test_pictures_outside_a_set_folder_are_ignored(tmp_path):
    save_template(TEMPLATES["a"], tmp_path / "a.png")
    assert load_templates(tmp_path) == {}


def test_load_templates_from_a_missing_folder_is_empty(tmp_path):
    assert load_templates(tmp_path / "nowhere") == {}


def test_record_templates_saves_all_26_letters(tmp_path, monkeypatch, capsys):
    typed = {}
    misses = []

    def fake_input(prompt=""):
        typed["group"] = prompt.split("type ")[1].split(" ")[0].lower()

    def fake_grab(box):
        if typed["group"] == "fghij" and not misses:
            misses.append(1)
            return draw_board([])
        return draw_board([(typed["group"], None)])

    monkeypatch.setattr(letters, "select_region", lambda: (0, 0, 220, 264))
    monkeypatch.setattr(letters, "grab", fake_grab)
    monkeypatch.setattr("builtins.input", fake_input)
    letters.record_templates(tmp_path / "light")

    out = capsys.readouterr().out
    assert "Couldn't find those letters" in out
    assert "What I saw is saved in" in out
    assert not (tmp_path / "light" / "_last_try.png").exists()
    saved = load_templates(tmp_path)["light"]
    assert sorted(saved) == list(LETTERS)
    assert "".join(closest_letter(draw_tile(letter, 1, 38), saved)[0] for letter in LETTERS) == LETTERS


def test_record_templates_stops_without_a_box(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(letters, "select_region", lambda: None)
    letters.record_templates(tmp_path)
    assert "No box selected" in capsys.readouterr().out
