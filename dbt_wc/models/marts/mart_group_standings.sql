WITH standings AS (
    SELECT * FROM {{ ref('stg_standings') }}
),

teams AS (
    SELECT * FROM {{ ref('stg_teams') }}
)

SELECT
    s.match_group,
    s.position,
    s.team_name,
    s.tla,
    t.country,
    t.crest_url,
    s.played,
    s.won,
    s.drawn,
    s.lost,
    s.goals_for,
    s.goals_against,
    s.goal_diff,
    s.points,
    s.win_rate_pct,
    s.goals_per_game,
    s.form,

    -- Qualification status
    CASE
        WHEN s.played = 0 THEN 'Not started'
        WHEN s.position <= 2 THEN 'Qualifying'
        WHEN s.position = 3 THEN 'Possible third'
        ELSE 'Eliminated'
    END                             AS qualification_status,

    -- Tunisia flag
    CASE WHEN LOWER(s.team_name) LIKE '%tunisia%'
         THEN TRUE ELSE FALSE
    END                             AS is_tunisia

FROM standings s
LEFT JOIN teams t ON s.team_id = t.team_id
ORDER BY s.match_group, s.position