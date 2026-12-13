import pytest

from lab.models import Team, Match


from datetime import date

from pydantic import ValidationError



def test_name_team():
    team = Team(name = "Tigres")
    assert team.name == "Tigres"


def test_name_team_without_spaces(): 
    team = Team(name = "   Tigres    ")
    assert team.name == "Tigres"


def test_name_team_missing(): 
    with pytest.raises(ValidationError):
        Team(name=" ")

        
def test_name_team_field_missing(): 
    with pytest.raises(ValidationError):
        Team()


def test_name_team_without_spaces(): 
    team = Team(name = "   Tigres    ")
    assert team.name == "Tigres"


def test_match_validate_date(): 

    match = Match(
        home_team={"name": "Tigres"},
        away_team={"name": "Rayados"},
        home_goals=2,
        away_goals=1,
        match_date="2026-12-13",
    )

    assert date(2026, 12, 13) == match.match_date



def test_match_correct():
    match = Match(
        home_team={"name": "Tigres"},
        away_team={"name": "Rayados"},
        home_goals=0,
        away_goals=0,
        match_date="2026-12-13",
    )     
    assert match.home_goals == 0
    assert match.away_goals == 0





def test_match_negative_result():
    with pytest.raises(ValidationError):
        Match(
            home_team={"name": "Tigres"},
            away_team={"name": "Rayados"},
            home_goals=-1,
            away_goals=1,
            match_date="2026-12-13",
        )


def test_match_samge_team():
    with pytest.raises(ValidationError):
        Match(
            home_team={"name": "Tigres"},
            away_team={"name": "Tigres"},
            home_goals=-1,
            away_goals=1,
            match_date="2026-12-13",
        )
