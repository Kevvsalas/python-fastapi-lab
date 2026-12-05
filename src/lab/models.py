from pydantic import BaseModel, StringConstraints
from typing  import Annotated


class Team(BaseModel):
    name: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]