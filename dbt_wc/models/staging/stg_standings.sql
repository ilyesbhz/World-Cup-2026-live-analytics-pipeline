WITH source AS (
    SELECT * FROM {{ source('wc2026_raw', 'standings') }}
)

SELECT
    team_id,
    team_name,
    tla,
    standing_group                              AS match_group,
    position,
    played,
    won,
    drawn,
    lost,
    goals_for,
    goals_against,
    goal_diff,
    points,
    form,

    -- Derived
    CASE
        WHEN played > 0
        THEN ROUND(won::NUMERIC / played * 100, 1)
        ELSE 0
    END                                         AS win_rate_pct,

    CASE
        WHEN played > 0
        THEN ROUND(goals_for::NUMERIC / played, 2)
        ELSE 0
    END                                         AS goals_per_game,

    fetched_at
FROM source
WHERE team_id IS NOT NULL