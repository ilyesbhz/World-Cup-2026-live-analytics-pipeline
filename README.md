# World Cup 2026 — Live Analytics Pipeline 🏆

A real-time end-to-end data engineering project tracking the FIFA World Cup 2026
live as it happens. Built with a modern data stack: Prefect orchestration,
PostgreSQL storage, dbt transformations, and Power BI dashboards.

🇹🇳 Special focus on Tunisia's campaign — their first World Cup appearance
in this edition.

---

## Live Pipeline Architecture

```
football-data.org API (every 30 min)
              ↓
     Prefect Flow (orchestration)
              ↓
    ┌─────────────────────┐
    │   PostgreSQL        │
    │   wc2026_raw        │  ← raw layer
    │   ├── teams         │
    │   ├── matches       │
    │   ├── standings     │
    │   └── scorers       │
    └─────────────────────┘
              ↓
    ┌─────────────────────┐
    │   dbt               │
    │   staging views     │  ← clean + cast
    │   mart tables       │  ← analytics-ready
    └─────────────────────┘
              ↓
    Power BI Dashboard (4 pages)
```

| Layer | Tool | Details |
|---|---|---|
| Source | football-data.org API | Free tier, 10 req/min, live World Cup data |
| Orchestration | Prefect 3 | Flow with retries, rate limiting, logging |
| Storage | PostgreSQL 18 | Raw schema with upsert logic |
| Transformation | dbt 1.8 | 3 staging views + 3 mart tables |
| Visualisation | Power BI Desktop | 4-page live dashboard |

---

## Tournament Coverage

- **48 teams** — all participating nations
- **104 matches** — group stage through final
- **Competition dates** — June 11 to July 19, 2026
- **Host countries** — USA, Canada, Mexico

### Data refreshed every 30 minutes:
- Live and finished match scores
- Group stage standings
- Top scorers leaderboard
- Team information

---

## Tech Stack

```
Python 3.13        Extract + orchestration
Prefect 3          Pipeline scheduling and monitoring
httpx              Async-ready HTTP client with retry logic
PostgreSQL 18      Raw data storage with upsert
dbt 1.8 (postgres) SQL transformations with tests + docs
Power BI Desktop   Interactive 4-page dashboard
rich               Beautiful terminal output
python-dotenv      Environment variable management
```

---

## dbt Models

### Staging (views — fast, no storage)
| Model | Source | Rows | Description |
|---|---|---|---|
| `stg_matches` | wc2026_raw.matches | 104 | Cleaned matches with score casting and derived columns |
| `stg_standings` | wc2026_raw.standings | 48 | Standings with win rate and goals per game |
| `stg_teams` | wc2026_raw.teams | 48 | Team information |

### Marts (tables — analytics-ready)
| Model | Rows | Description |
|---|---|---|
| `mart_matches` | 104 | All matches with result type, Tunisia flag, high scoring flag |
| `mart_group_standings` | 48 | Standings joined with team details and qualification status |
| `mart_tournament_stats` | 1 | Aggregated tournament KPIs — goals, win rates, match counts |

### Key derived columns
- `result_type` — HOME_WIN / AWAY_WIN / DRAW
- `total_goals` — sum of both teams' scores
- `high_scoring` — TRUE if 4+ goals
- `tunisia_match` — TRUE if Tunisia is playing
- `qualification_status` — Qualifying / Possible third / Eliminated
- `win_rate_pct` — wins / games played × 100

---

## Power BI Dashboard (4 pages)

### Page 1 — Tournament Overview
- KPI cards: total matches, matches played, goals scored, avg goals/match
- Results breakdown: home wins vs away wins vs draws
- Match schedule timeline
- Matches by stage

### Page 2 — Group Standings
- Full standings table with conditional formatting
- Group stage slicer (filter by group)
- Goals per game bar chart
- 🇹🇳 Tunisia points KPI card

### Page 3 — Match Results
- Finished matches table with scores
- Goals distribution chart
- Tunisia match filter
- High-scoring match highlights

### Page 4 — Live Tracker
- Upcoming scheduled matches
- Next Tunisia match countdown
- Stage progress (finished vs remaining)
- Live match indicator

---

## Project Structure

```
worldcup2026/
├── extract/
│   ├── __init__.py
│   ├── client.py          # football-data.org API client with rate limiting
│   └── extract.py         # Extract teams, matches, standings, scorers
├── load/
│   ├── __init__.py
│   └── load.py            # Upsert DataFrames into PostgreSQL
├── orchestration/
│   ├── __init__.py
│   ├── pipeline.py        # Prefect flow — E → T → L
│   └── scheduler.py       # Run every 30 minutes
├── dbt_wc/
│   ├── models/
│   │   ├── staging/
│   │   │   ├── sources.yml
│   │   │   ├── stg_matches.sql
│   │   │   ├── stg_standings.sql
│   │   │   └── stg_teams.sql
│   │   └── marts/
│   │       ├── schema.yml
│   │       ├── mart_matches.sql
│   │       ├── mart_group_standings.sql
│   │       └── mart_tournament_stats.sql
│   └── dbt_project.yml
├── dashboards/
│   └── worldcup2026.pbix  # Power BI report
├── screenshots/           # Dashboard screenshots
├── .env                   # API key + DB credentials (not committed)
├── requirements.txt
└── README.md
```

---

## How to Run

### 1. Clone and install

```bash
git clone https://github.com/yourusername/worldcup2026
cd worldcup2026
pip install -r requirements.txt
```

### 2. Get a free API key

Register at [football-data.org](https://www.football-data.org/client/register)
— free tier includes World Cup data.

### 3. Configure credentials

Create `.env` in the root folder:
```
DATABASE_URL=postgresql+psycopg2://bi_user:bipassword@localhost:5432/ecommerce_dw
FOOTBALL_API_KEY=your_api_key_here
FOOTBALL_API_BASE=https://api.football-data.org/v4
WC_COMPETITION_CODE=WC
```

### 4. Set up PostgreSQL

```sql
CREATE DATABASE ecommerce_dw;
CREATE USER bi_user WITH PASSWORD 'bipassword';
GRANT ALL PRIVILEGES ON DATABASE ecommerce_dw TO bi_user;
```

### 5. Run the pipeline once

```bash
python orchestration/pipeline.py
```

### 6. Build dbt models

```bash
cd dbt_wc
dbt run
dbt test
dbt docs serve --port 8086
```

### 7. Start the scheduler (runs every 30 min)

```bash
cd ..
python orchestration/scheduler.py
```

### 8. Open Power BI

Open `dashboards/worldcup2026.pbix` in Power BI Desktop.
Connect to PostgreSQL:
```
Host:     host.docker.internal (or localhost)
Database: ecommerce_dw
Schema:   wc2026_dev_marts
```
Hit **Refresh** to pull latest data.

---

## API Rate Limiting

The free tier of football-data.org allows 10 requests/minute.
The client automatically enforces a 6.5-second delay between requests.
A full pipeline run (4 endpoints) takes ~30 seconds.

---

## Prefect Flow

The pipeline is a Prefect 3 flow with three tasks:

```
extract_task  (retries=3, retry_delay=30s)
      ↓
load_task     (retries=2, retry_delay=15s)
      ↓
dbt_task      (runs dbt run after each load)
```

Monitor runs at `http://127.0.0.1:4200` when Prefect server is running.

---

## dbt Lineage

```
wc2026_raw.matches   wc2026_raw.standings   wc2026_raw.teams
       ↓                      ↓                    ↓
  stg_matches           stg_standings          stg_teams
       ↓                      ↓                    ↓
  mart_matches     mart_group_standings    mart_tournament_stats
```

View the full interactive lineage graph:
```bash
cd dbt_wc
dbt docs generate
dbt docs serve --port 8086
```

---

## Tunisia Campaign Tracker 🇹🇳

The pipeline automatically flags Tunisia-related data:
- `tunisia_match = TRUE` in `mart_matches` for all Tunisia games
- `is_tunisia = TRUE` in `mart_group_standings`
- Power BI Page 2 has a dedicated Tunisia KPI card
- Power BI Page 3 has a Tunisia match slicer

---

## Requirements

```
prefect
httpx
pandas
sqlalchemy
psycopg2-binary
python-dotenv
rich
dbt-postgres==1.8.0
```

---

## Data Source

[football-data.org](https://www.football-data.org) — Football data API.
Free tier covers major competitions including FIFA World Cup.
Data refreshed every few minutes during live matches.

---

## Skills Demonstrated

- **API engineering** — rate limiting, retries, pagination-ready client
- **Pipeline orchestration** — Prefect flows, tasks, scheduling, retry logic
- **Upsert patterns** — idempotent loads using ON CONFLICT DO UPDATE
- **dbt** — staging/mart separation, derived columns, tests, documentation
- **Live data engineering** — 30-minute refresh cycle during active tournament
- **Power BI** — DAX measures, live PostgreSQL connection, 4-page report
- **Data modelling** — raw → staging → marts layered architecture

---

## Author

**Ilyes Ben Harzallah**


*Built during the FIFA World Cup 2026 — June 2026*