"""Tests for the mission brief generator (app/generator.py)."""

import pytest

from app.generator import VALID_THEMES, generate_brief


def test_exploration_level_3_contains_required_phrases():
    # This is the exact example given in the assignment's requirements.
    brief = generate_brief("exploration", 3)
    assert "chart the uncharted sector" in brief
    assert "level 3 challenges" in brief


@pytest.mark.parametrize("theme", VALID_THEMES)
@pytest.mark.parametrize("difficulty", [1, 2, 3, 4, 5])
def test_every_theme_and_difficulty_combination_works(theme, difficulty):
    brief = generate_brief(theme, difficulty)
    assert isinstance(brief, str)
    assert f"level {difficulty} challenges" in brief


def test_briefs_are_unique_for_identical_inputs():
    briefs = {generate_brief("rescue", 2) for _ in range(20)}
    assert len(briefs) == 20


def test_theme_is_case_and_whitespace_insensitive():
    brief = generate_brief("  RESCUE ", 2)
    assert "locate and recover the stranded crew" in brief


@pytest.mark.parametrize("bad_theme", ["unknown", "", "   ", "space-pirates"])
def test_invalid_theme_raises_value_error(bad_theme):
    with pytest.raises(ValueError):
        generate_brief(bad_theme, 3)


@pytest.mark.parametrize("bad_difficulty", [0, 6, -1, 100])
def test_difficulty_out_of_range_raises_value_error(bad_difficulty):
    with pytest.raises(ValueError):
        generate_brief("exploration", bad_difficulty)


@pytest.mark.parametrize("bad_difficulty", ["3", 2.5, None, "", True])
def test_non_integer_difficulty_raises_value_error(bad_difficulty):
    with pytest.raises(ValueError):
        generate_brief("exploration", bad_difficulty)