class LabError(Exception):
    """Base error for the lab package."""


class MatchDataError(LabError):
    """Raised when match data cannot be validated."""
    def __init__(self, num_match: int):
        self.num_match = num_match
        super().__init__(f"Match #{num_match} is invalid")



