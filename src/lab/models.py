from pydantic import BaseModel, StringConstraints, Field, model_validator
from typing  import Annotated
from datetime import date

class Team(BaseModel):
    name: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]







class Match(BaseModel): 
    home_team: Team
    away_team: Team
    home_goals: int = Field(ge=0)
    away_goals: int = Field(ge=0)
    match_date: date 
    @model_validator(mode="after")
    def check_teams(self):
        if self.away_team.name.lower() == self.home_team.name.lower():
            raise ValueError("teams must be different")
        return self




