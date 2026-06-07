import os
import time
import httpx
from rich.console import Console
from dotenv import load_dotenv

load_dotenv()

console = Console()

API_KEY  = os.getenv("FOOTBALL_API_KEY")
BASE_URL = os.getenv("FOOTBALL_API_BASE", "https://api.football-data.org/v4")
WC_CODE  = os.getenv("WC_COMPETITION_CODE", "WC")

HEADERS  = {
    "X-Auth-Token": API_KEY,
    "Accept":       "application/json"
}

# Free tier: 10 requests/minute → 1 request every 6 seconds
RATE_LIMIT_DELAY = 6.5


class FootballAPIClient:
    def __init__(self):
        self.client    = httpx.Client(headers=HEADERS, timeout=30)
        self.last_call = 0

    def _get(self, endpoint: str, params: dict = None) -> dict:
        # Enforce rate limit
        elapsed = time.time() - self.last_call
        if elapsed < RATE_LIMIT_DELAY:
            time.sleep(RATE_LIMIT_DELAY - elapsed)

        url = f"{BASE_URL}{endpoint}"

        for attempt in range(3):
            try:
                resp = self.client.get(url, params=params)
                self.last_call = time.time()

                if resp.status_code == 200:
                    return resp.json()
                elif resp.status_code == 429:
                    console.print(f"  [yellow]Rate limited — waiting 60s[/yellow]")
                    time.sleep(60)
                elif resp.status_code == 403:
                    console.print(f"  [red]403 Forbidden — check API key[/red]")
                    raise PermissionError("Invalid API key")
                else:
                    console.print(
                        f"  [yellow]HTTP {resp.status_code} on attempt "
                        f"{attempt+1}/3[/yellow]"
                    )
                    time.sleep(5)

            except httpx.TimeoutException:
                console.print(f"  [yellow]Timeout on attempt {attempt+1}/3[/yellow]")
                time.sleep(10)

        raise RuntimeError(f"Failed after 3 attempts: {endpoint}")

    # ── Endpoints ─────────────────────────────────────────────

    def get_competition(self) -> dict:
        """Competition metadata — name, dates, number of teams."""
        return self._get(f"/competitions/{WC_CODE}")

    def get_teams(self) -> dict:
        """All teams in the World Cup."""
        return self._get(f"/competitions/{WC_CODE}/teams")

    def get_standings(self) -> dict:
        """Current group stage standings."""
        return self._get(f"/competitions/{WC_CODE}/standings")

    def get_matches(self, status: str = None) -> dict:
        params = {"status": status} if status else {}
        return self._get(f"/competitions/{WC_CODE}/matches", params=params)

    def get_match(self, match_id: int) -> dict:
        return self._get(f"/matches/{match_id}")

    def get_scorers(self, limit: int = 20) -> dict:
        return self._get(
            f"/competitions/{WC_CODE}/scorers",
            params={"limit": limit}
        )

    def close(self):
        self.client.close()


if __name__ == "__main__":
    console.print("\n[bold]Testing API connection...[/bold]\n")
    client = FootballAPIClient()

    try:
        comp = client.get_competition()
        console.print(f"  [green]✓[/green] Competition: {comp.get('name')}")
        console.print(f"  [green]✓[/green] Area: {comp.get('area', {}).get('name')}")
        console.print(f"  [green]✓[/green] Start: {comp.get('currentSeason', {}).get('startDate')}")
        console.print(f"  [green]✓[/green] End:   {comp.get('currentSeason', {}).get('endDate')}")
        teams = client.get_teams()
        console.print(f"  [green]✓[/green] Teams registered: {len(teams.get('teams', []))}")
    finally:
        client.close()

    console.print("\n[bold green]API connection successful.[/bold green]\n")