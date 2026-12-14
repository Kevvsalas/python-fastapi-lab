import json


from lab.models import Match
from lab.exceptions import MatchDataError
from pydantic import ValidationError


def load_matches(path: str) -> list[Match]: 

    """Read a JSON file and return a list of validated matches."""

    with open(path, encoding="utf-8") as f: 
        matches = json.load(f)

        matches_valid = []
        for i,m in enumerate(matches, start=1):
            try:
                match_valid = Match(**m)
                matches_valid.append(match_valid)
        
            except ValidationError as e:
               raise MatchDataError(i) from e
        return matches_valid
