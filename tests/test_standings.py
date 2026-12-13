from lab.models import Match
from lab.standings import calculate_points


def make_match(home_goals: int, away_goals: int) -> Match:
    """Helper: build a valid match with only the score changing."""
    return Match(
        home_team={"name": "Tigres"},
        away_team={"name": "Rayados"},
        home_goals=home_goals,
        away_goals=away_goals,
        match_date="2026-12-13",
    )


def test_home_win_gives_three_points_to_home():
    match = make_match(2, 1)
    points = calculate_points(match)

    assert (3,0) == points


def test_draw_gives_one_point_each():
    match = make_match(0, 0)
    points = calculate_points(match)
    assert (1,1) == points


def test_away_win_gives_three_points_to_away():
    match = make_match(1, 3)
    points = calculate_points(match)
    assert (0,3) == points