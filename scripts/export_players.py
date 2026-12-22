"""Exporta jugadores de la base de futbol11remake (Supabase) a CSV para practicar pandas.

Origen de los datos: dataset publico "Football Data from Transfermarkt" (Kaggle, dcaribou),
cargado en Supabase por el ETL de futbol11remake. Se exporta la temporada 2024/25, que
cubre Premier League, LaLiga, Serie A, Bundesliga y Ligue 1 (Liga MX esta en la base pero
no tiene estadisticas por temporada).

Solo hace peticiones GET a la API REST con la clave publica (publishable/anon): no escribe
nada en la base. Lee SUPABASE_URL y SUPABASE_ANON_KEY del entorno o del archivo .env.

Genera:
    data/players.csv        datos limpios
    data/players_dirty.csv  copia con errores puestos a proposito (semilla fija)

Uso:
    python scripts/export_players.py
"""

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

SEASON = "2024/25"
SAMPLE_SIZE = 800
SEED = 42
PAGE_SIZE = 1000

COLUMNS = [
    "player_name",
    "team",
    "league",
    "position",
    "nationality",
    "birth_date",
    "appearances",
    "goals",
    "assists",
    "market_value_eur",
]

# Errores que se meten en players_dirty.csv
DUPLICATE_ROWS = 5
MISSING_PER_COLUMN = {"nationality": 4, "goals": 4}
MESSY_TEAM_NAMES = 6


def load_env_file(path: Path) -> None:
    """Carga KEY=valor de un .env sin pisar variables que ya existan en el entorno."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def get_config() -> tuple[str, str]:
    load_env_file(ROOT / ".env")
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_ANON_KEY", "").strip()
    if not url or not key:
        raise SystemExit("Faltan SUPABASE_URL y/o SUPABASE_ANON_KEY (en el entorno o en .env).")
    # Acepta la URL del proyecto con o sin /rest/v1 al final
    url = url.removesuffix("/rest/v1")
    return url, key


def fetch_all(base_url: str, key: str, table: str, params: dict[str, str]) -> list[dict]:
    """Descarga todas las filas de una consulta, paginando de PAGE_SIZE en PAGE_SIZE."""
    rows: list[dict] = []
    offset = 0
    while True:
        query = urllib.parse.urlencode({**params, "limit": PAGE_SIZE, "offset": offset})
        request = urllib.request.Request(
            f"{base_url}/rest/v1/{table}?{query}",
            headers={"apikey": key, "Accept": "application/json"},
            method="GET",
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            page = json.load(response)
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            return rows
        offset += PAGE_SIZE


def build_players(base_url: str, key: str) -> pd.DataFrame:
    select = (
        "appearances,goals,assists,minutes_played,market_value_eur,"
        "season:seasons!inner(label),"
        "club:clubs(name),"
        "league:leagues(name),"
        "player:players(external_ref,common_name,birth_date,"
        "nationality:countries!nationality_country_id(name),"
        "position:positions(name_es))"
    )
    stats = fetch_all(
        base_url,
        key,
        "player_season_stats",
        {"select": select, "season.label": f"eq.{SEASON}", "order": "id"},
    )

    df = pd.DataFrame(
        {
            "player_ref": s["player"]["external_ref"],
            "player_name": s["player"]["common_name"],
            "team": s["club"]["name"],
            "league": s["league"]["name"],
            "position": s["player"]["position"]["name_es"],
            "nationality": s["player"]["nationality"]["name"],
            "birth_date": s["player"]["birth_date"],
            "appearances": s["appearances"],
            "goals": s["goals"],
            "assists": s["assists"],
            "minutes_played": s["minutes_played"],
            "market_value_eur": s["market_value_eur"],
        }
        for s in stats
    )
    print(f"Filas de la temporada {SEASON} en la base: {len(df)}")

    # Si un jugador cambio de club a mitad de temporada tiene varias filas:
    # se queda la del club donde jugo mas minutos, para tener un jugador por fila.
    df = (
        df.sort_values(["minutes_played", "player_ref"], ascending=[False, True])
        .drop_duplicates("player_ref")
        .sample(n=SAMPLE_SIZE, random_state=SEED)
        .sort_values(["league", "team", "player_name"])
        .reset_index(drop=True)
    )

    # Enteros que admiten vacios, para que el CSV diga 3 y no 3.0
    for column in ["appearances", "goals", "assists", "market_value_eur"]:
        df[column] = df[column].astype("Int64")

    return df.reindex(columns=COLUMNS)


def mess_team_name(name: str, variant: int) -> str:
    variants = [
        str.upper,
        str.lower,
        lambda s: f"  {s}",
        lambda s: f"{s}   ",
        lambda s: f" {s.lower()} ",
        lambda s: f"{s.upper()} ",
    ]
    return variants[variant % len(variants)](name)


def build_dirty(clean: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    dirty = clean.copy()

    # Filas distintas para cada tipo de error, asi los duplicados quedan identicos
    # a su original y los conteos son exactos.
    n_missing = sum(MISSING_PER_COLUMN.values())
    picked = rng.choice(len(dirty), DUPLICATE_ROWS + n_missing + MESSY_TEAM_NAMES, replace=False)
    duplicate_idx = picked[:DUPLICATE_ROWS]
    missing_idx = picked[DUPLICATE_ROWS : DUPLICATE_ROWS + n_missing]
    team_idx = picked[DUPLICATE_ROWS + n_missing :]

    start = 0
    for column, count in MISSING_PER_COLUMN.items():
        dirty.loc[missing_idx[start : start + count], column] = pd.NA
        start += count

    for variant, idx in enumerate(team_idx):
        original = dirty.at[idx, "team"]
        dirty.at[idx, "team"] = mess_team_name(original, variant)
        assert dirty.at[idx, "team"] != original

    dirty = pd.concat([dirty, dirty.loc[duplicate_idx]], ignore_index=True)
    return dirty.sample(frac=1, random_state=SEED).reset_index(drop=True)


def main() -> None:
    base_url, key = get_config()
    DATA_DIR.mkdir(exist_ok=True)

    clean = build_players(base_url, key)
    clean.to_csv(DATA_DIR / "players.csv", index=False, encoding="utf-8")
    print(f"data/players.csv: {len(clean)} filas, {len(clean.columns)} columnas")

    dirty = build_dirty(clean)
    dirty.to_csv(DATA_DIR / "players_dirty.csv", index=False, encoding="utf-8")
    print(f"data/players_dirty.csv: {len(dirty)} filas")


if __name__ == "__main__":
    main()
