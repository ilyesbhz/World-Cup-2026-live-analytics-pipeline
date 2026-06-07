WITH matches AS (
    SELECT * FROM {{ ref('stg_matches') }}
),

finished AS (
    SELECT * FROM matches WHERE status = 'FINISHED'
)

SELECT
    COUNT(*)                                    AS total_matches_played,
    COALESCE(SUM(total_goals), 0)               AS total_goals,
    ROUND(AVG(total_goals)::NUMERIC, 2)         AS avg_goals_per_match,
    MAX(total_goals)                            AS highest_scoring_match,
    SUM(CASE WHEN result_type = 'HOME_WIN'
             THEN 1 ELSE 0 END)                 AS home_wins,
    SUM(CASE WHEN result_type = 'AWAY_WIN'
             THEN 1 ELSE 0 END)                 AS away_wins,
    SUM(CASE WHEN result_type = 'DRAW'
             THEN 1 ELSE 0 END)                 AS draws,
    ROUND(
        100.0 * SUM(CASE WHEN result_type = 'HOME_WIN'
                         THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0)
    ::NUMERIC, 1)                               AS home_win_pct

FROM finished