WITH source AS (
    SELECT * FROM {{ source('wc2026_raw', 'teams') }}
)

SELECT
    team_id,
    name            AS team_name,
    short_name,
    tla,
    country,
    crest_url,
    founded,
    venue,
    fetched_at
FROM source
WHERE team_id IS NOT NULL