import pandas as pd
from datetime import datetime, timezone
from rich.console import Console
from extract.client import FootballAPIClient

console = Console()


def extract_teams(client: FootballAPIClient) -> pd.DataFrame:
    console.print("  Extracting teams...")
    data  = client.get_teams()
    teams = data.get("teams", [])

    rows = []
    for t in teams:
        rows.append({
            "team_id":   t["id"],
            "name":      t["name"],
            "short_name": t.get("shortName"),
            "tla":       t.get("tla"),
            "crest_url": t.get("crest"),
            "country":   t.get("area", {}).get("name"),
            "founded":   t.get("founded"),
            "venue":     t.get("venue"),
            "fetched_at": datetime.now(timezone.utc)
        })

    df = pd.DataFrame(rows)
    console.print(f"  [green]✓[/green] {len(df)} teams")
    return df


def extract_matches(client: FootballAPIClient) -> pd.DataFrame:
    console.print("  Extracting matches...")
    data    = client.get_matches()
    matches = data.get("matches", [])

    rows = []
    for m in matches:
        home = m.get("homeTeam", {})
        away = m.get("awayTeam", {})
        score = m.get("score", {})
        full  = score.get("fullTime", {})
        half  = score.get("halfTime", {})

        rows.append({
            "match_id":        m["id"],
            "utc_date":        m.get("utcDate"),
            "status":          m.get("status"),
            "matchday":        m.get("matchday"),
            "stage":           m.get("stage"),
            "group":           m.get("group"),
            "home_team_id":    home.get("id"),
            "home_team_name":  home.get("name"),
            "away_team_id":    away.get("id"),
            "away_team_name":  away.get("name"),
            "home_score_ft":   full.get("home"),
            "away_score_ft":   full.get("away"),
            "home_score_ht":   half.get("home"),
            "away_score_ht":   half.get("away"),
            "winner":          score.get("winner"),
            "duration":        score.get("duration"),
            "referee":         m.get("referees", [{}])[0].get("name")
                               if m.get("referees") else None,
            "fetched_at":      datetime.now(timezone.utc)
        })

    df = pd.DataFrame(rows)
    df["utc_date"] = pd.to_datetime(df["utc_date"], utc=True)

    finished  = df[df["status"] == "FINISHED"]
    scheduled = df[df["status"] == "SCHEDULED"]
    live      = df[df["status"].isin(["IN_PLAY", "PAUSED", "LIVE"])]

    console.print(
        f"  [green]✓[/green] {len(df)} matches — "
        f"{len(finished)} finished, "
        f"{len(live)} live, "
        f"{len(scheduled)} scheduled"
    )
    
    df = df.rename(columns={"group": "match_group"})
    return df


def extract_standings(client: FootballAPIClient) -> pd.DataFrame:
    console.print("  Extracting standings...")
    data  = client.get_standings()
    standings = data.get("standings", [])

    rows = []
    for group in standings:
        group_name = group.get("group", group.get("stage"))
        for entry in group.get("table", []):
            team = entry.get("team", {})
            rows.append({
                "group":          group_name,
                "position":       entry.get("position"),
                "team_id":        team.get("id"),
                "team_name":      team.get("name"),
                "tla":            team.get("tla"),
                "played":         entry.get("playedGames"),
                "won":            entry.get("won"),
                "drawn":          entry.get("draw"),
                "lost":           entry.get("lost"),
                "goals_for":      entry.get("goalsFor"),
                "goals_against":  entry.get("goalsAgainst"),
                "goal_diff":      entry.get("goalDifference"),
                "points":         entry.get("points"),
                "form":           entry.get("form"),
                "fetched_at":     datetime.now(timezone.utc)
            })

    df = pd.DataFrame(rows)
    console.print(f"  [green]✓[/green] {len(df)} group standings rows")
    df = df.rename(columns={"group": "standing_group"})
    return df


def extract_scorers(client: FootballAPIClient,
                    limit: int = 30) -> pd.DataFrame:
    console.print("  Extracting top scorers...")
    data    = client.get_scorers(limit=limit)
    scorers = data.get("scorers", [])

    rows = []
    for s in scorers:
        player = s.get("player", {})
        team   = s.get("team",   {})
        rows.append({
            "player_id":    player.get("id"),
            "player_name":  player.get("name"),
            "nationality":  player.get("nationality"),
            "position":     player.get("position"),
            "team_id":      team.get("id"),
            "team_name":    team.get("name"),
            "goals":        s.get("goals"),
            "assists":      s.get("assists"),
            "penalties":    s.get("penalties"),
            "played":       s.get("playedMatches"),
            "fetched_at":   datetime.now(timezone.utc)
        })

    df = pd.DataFrame(rows)
    console.print(f"  [green]✓[/green] {len(df)} scorers")
    return df


def extract_all(client: FootballAPIClient) -> dict[str, pd.DataFrame]:
    console.print("\n[bold]Extracting World Cup data...[/bold]")

    return {
        "teams":     extract_teams(client),
        "matches":   extract_matches(client),
        "standings": extract_standings(client),
        "scorers":   extract_scorers(client),
    }


if __name__ == "__main__":
    client = FootballAPIClient()
    try:
        data = extract_all(client)
        console.print("\n[bold green]Extraction complete.[/bold green]")
        for name, df in data.items():
            console.print(f"  {name}: {df.shape[0]} rows × {df.shape[1]} cols")
    finally:
        client.close()