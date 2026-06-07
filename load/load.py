import pandas as pd
from sqlalchemy import create_engine, text
from rich.console import Console
from dotenv import load_dotenv
import os

load_dotenv()
console  = Console()
engine   = create_engine(os.getenv("DATABASE_URL"), pool_pre_ping=True)
SCHEMA   = "wc2026_raw"


def setup_schema():
    with engine.connect() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))
        conn.commit()
    console.print(f"  [green]✓[/green] Schema '{SCHEMA}' ready")


def upsert(df: pd.DataFrame, table: str,
           conflict_cols: list[str]):
    """
    Upsert DataFrame into PostgreSQL table.
    Inserts new rows, updates existing ones on conflict.
    """
    if df.empty:
        console.print(f"  [yellow]SKIP[/yellow] {table} — empty DataFrame")
        return 0

    tmp = f"_tmp_{table}"

    with engine.connect() as conn:
        # Write to temp table
        df.to_sql(tmp, conn, schema=SCHEMA,
                  if_exists="replace", index=False)

        # Upsert from temp into real table
        cols        = df.columns.tolist()
        col_list    = ", ".join(cols)
        update_cols = [c for c in cols if c not in conflict_cols]
        update_set  = ", ".join(
            [f"{c} = EXCLUDED.{c}" for c in update_cols]
        )
        conflict    = ", ".join(conflict_cols)

        conn.execute(text(f"""
            INSERT INTO {SCHEMA}.{table} ({col_list})
            SELECT {col_list} FROM {SCHEMA}.{tmp}
            ON CONFLICT ({conflict})
            DO UPDATE SET {update_set}
        """))

        # Drop temp table
        conn.execute(text(f"DROP TABLE IF EXISTS {SCHEMA}.{tmp}"))
        conn.commit()

    console.print(
        f"  [green]✓[/green] Upserted {len(df)} rows → {SCHEMA}.{table}"
    )
    return len(df)


def create_tables():
    """Create raw tables with proper types if they don't exist."""
    with engine.connect() as conn:

        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {SCHEMA}.teams (
                team_id     INT PRIMARY KEY,
                name        TEXT,
                short_name  TEXT,
                tla         TEXT,
                crest_url   TEXT,
                country     TEXT,
                founded     INT,
                venue       TEXT,
                fetched_at  TIMESTAMPTZ
            )
        """))

        conn.execute(text(f"""
    CREATE TABLE IF NOT EXISTS {SCHEMA}.matches (
        match_id        INT PRIMARY KEY,
        utc_date        TIMESTAMPTZ,
        status          TEXT,
        matchday        INT,
        stage           TEXT,
        match_group     TEXT,
        home_team_id    INT,
        home_team_name  TEXT,
        away_team_id    INT,
        away_team_name  TEXT,
        home_score_ft   TEXT,
        away_score_ft   TEXT,
        home_score_ht   TEXT,
        away_score_ht   TEXT,
        winner          TEXT,
        duration        TEXT,
        referee         TEXT,
        fetched_at      TIMESTAMPTZ
    )
"""))

        conn.execute(text(f"""
    CREATE TABLE IF NOT EXISTS {SCHEMA}.standings (
        team_id         INT,
        standing_group  TEXT,
        fetched_at      TIMESTAMPTZ,
        position        INT,
        team_name       TEXT,
        tla             TEXT,
        played          INT,
        won             INT,
        drawn           INT,
        lost            INT,
        goals_for       INT,
        goals_against   INT,
        goal_diff       INT,
        points          INT,
        form            TEXT,
        PRIMARY KEY (team_id, standing_group)
    )
"""))

        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {SCHEMA}.scorers (
                player_id       INT PRIMARY KEY,
                player_name     TEXT,
                nationality     TEXT,
                position        TEXT,
                team_id         INT,
                team_name       TEXT,
                goals           INT,
                assists         INT,
                penalties       INT,
                played          INT,
                fetched_at      TIMESTAMPTZ
            )
        """))

        conn.commit()
    console.print("  [green]✓[/green] Tables ready")


def load_all(data: dict[str, pd.DataFrame]):
    # Rename reserved words before loading
    data["matches"] = data["matches"].rename(columns={"group": "match_group"})
    data["standings"] = data["standings"].rename(columns={"group": "standing_group"})
    """Load all extracted DataFrames into PostgreSQL."""
    console.print("\n[bold]Loading to PostgreSQL...[/bold]")

    setup_schema()
    create_tables()

    upsert(data["teams"],     "teams",     ["team_id"])
    upsert(data["matches"],   "matches",   ["match_id"])
    upsert(data["standings"], "standings", ["team_id", "standing_group"])
    upsert(data["scorers"],   "scorers",   ["player_id"])