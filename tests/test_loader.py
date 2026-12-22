import json

import pytest
from pydantic import ValidationError

from lab.exceptions import MatchDataError
from lab.loader import load_matches
from lab.models import Match

match_data = [
    {
        "home_team": {"name": "Tigres"},
        "away_team": {"name": "Rayados"},
        "home_goals": 2,
        "away_goals": 1,
        "match_date": "2026-12-13",
    },
]


bad_match_data = [
    {
        "home_team": {"name": "Tigres"},
        "away_team": {"name": "Rayados"},
        "home_goals": 2,
        "away_goals": 1,
        "match_date": "2026-12-13",
    },
    {
        "home_team": {"name": "Pumas"},
        "away_team": {"name": "Chivas"},
        "home_goals": -2,
        "away_goals": 0,
        "match_date": "2026-12-14",
    },
]


def test_correct_file(tmp_path):

    match_path = tmp_path / "matchs.json"
    match_path.write_text(json.dumps(match_data), encoding="utf-8")
    matchs = load_matches(match_path)
    assert len(matchs) == 1
    match = matchs[0]
    assert isinstance(matchs[0], Match)
    assert match.home_team.name == "Tigres" and match.home_goals == 2


def test_bad_file(tmp_path):
    match_path = tmp_path / "matchs.json"
    match_path.write_text(json.dumps(bad_match_data), encoding="utf-8")

    with pytest.raises(MatchDataError) as e:
        load_matches(match_path)

    assert e.value.num_match == 2
    assert isinstance(e.value.__cause__, ValidationError)


# Crea un archivo de tests para el loader con estos tres casos:

# Archivo bueno (matches.json): revisa que regrese todos los partidos y que sean objetos Match, no diccionarios.
# Archivo malo (bad_matches.json): revisa que lance tu MatchDataError y que señale el número de partido correcto.
# Causa original: revisa que tu error conserve el de Pydantic que lo provocó.

# Pista: pytest.raises también te deja guardar el error capturado para inspeccionarlo. Busca "excinfo" en la documentación de pytest. Para la causa, investiga qué atributo llena Python cuando usas raise ... from.

# 3. Commit (5 min)

# En inglés y con prefijo test:.

# Terminaste cuando todo está en verde y, si quitas a propósito la regla de equipos distintos, falla el test de "mismo equipo". Luego regresa la regla.
