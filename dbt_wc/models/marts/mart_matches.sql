WITH matches AS (
    SELECT * FROM {{ ref('stg_matches') }}
)

SELECT
    match_id,
    match_date,
    match_date::DATE                            AS match_day,
    EXTRACT(HOUR FROM match_date)::INT          AS kickoff_hour,
    status,
    matchday,
    stage,
    match_group,
    home_team_name,
    away_team_name,
    home_score_ft,
    away_score_ft,
    home_score_ht,
    away_score_ht,
    total_goals,
    result_type,
    winner,
    referee,

    CASE
        WHEN LOWER(home_team_name) LIKE '%tunisia%'
          OR LOWER(away_team_name) LIKE '%tunisia%'
        THEN TRUE ELSE FALSE
    END                                         AS tunisia_match,

    CASE
        WHEN home_score_ft IS NOT NULL
        THEN home_score_ft - away_score_ft
    END                                         AS home_goal_diff,

    CASE
        WHEN total_goals >= 4 THEN TRUE
        ELSE FALSE
    END                                         AS high_scoring

FROM matches
ORDER BY match_date