from lab.models import Match



def calculate_points(match: Match) -> tuple[int, int]:


    if match.home_goals > match.away_goals:
        return 3,0
    elif match.home_goals < match.away_goals:
        return 0,3
    else:
        return 1,1
