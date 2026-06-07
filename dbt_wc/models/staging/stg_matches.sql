WITH source AS (
    SELECT * FROM {{ source('wc2026_raw', 'matches') }}
),

cleaned AS (
    SELECT
        match_id,
        utc_date::TIMESTAMPTZ                    AS match_date,
        status,
        matchday,
        stage,
        match_group,
        home_team_id,
        home_team_name,
        away_team_id,
        away_team_name,

        -- Cast scores safely — NULL until match is played
        CASE WHEN home_score_ft ~ '^\d+$'
             THEN home_score_ft::INT END          AS home_score_ft,
        CASE WHEN away_score_ft ~ '^\d+$'
             THEN away_score_ft::INT END          AS away_score_ft,
        CASE WHEN home_score_ht ~ '^\d+$'
             THEN home_score_ht::INT END          AS home_score_ht,
        CASE WHEN away_score_ht ~ '^\d+$'
             THEN away_score_ht::INT END          AS away_score_ht,

        winner,
        duration,
        referee,
        fetched_at,

        -- Derived
        CASE
            WHEN status = 'FINISHED' AND home_score_ft ~ '^\d+$'
             AND away_score_ft ~ '^\d+$'
            THEN (home_score_ft::INT + away_score_ft::INT)
        END                                       AS total_goals,

        CASE
            WHEN status = 'FINISHED'
            THEN CASE
                WHEN winner = home_team_name THEN 'HOME_WIN'
                WHEN winner = away_team_name THEN 'AWAY_WIN'
                ELSE 'DRAW'
            END
        END                                       AS result_type

    FROM source
    WHERE match_id IS NOT NULL
)

SELECT * FROM cleaned