from lab.models import Match



def calculate_points(match: Match) -> tuple[int, int]:


    if match.home_goals > match.away_goals:
        return 3,0
    elif match.home_goals < match.away_goals:
        return 0,3
    else:
        return 1,1


## Lo que necesitas saber
# - Los goles están en `match.home_goals` y `match.away_goals`.
# - `if / elif / else`: sin llaves ni paréntesis; dos puntos al final y sangría de 4 espacios. `elif` = `else if` de JS.
# - Regresar dos valores: `return 3, 0` → Python lo empaqueta en una tupla `(3, 0)`.
# - Comparar: `>` mayor, `<` menor, `==` igual.
# - `pass` = "no hagas nada". Bórralo cuando escribas tu lógica.
# - El texto entre `"""` es un docstring (como JSDoc).
