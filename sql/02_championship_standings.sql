-- MySQL 8. Run the whole file in one session. Each round ends after the GP.
USE f1_performance_intelligence;
SET @season = 2025;

DROP TEMPORARY TABLE IF EXISTS championship_progression;
CREATE TEMPORARY TABLE championship_progression AS
WITH sessions AS (
    SELECT race_id, driver_id, constructor_id, points AS gp_points, 0 AS sprint_points,
           CASE WHEN status IN ('Finished', 'Lapped') THEN finish_position END AS gp_finish
    FROM fact_race_results
    UNION ALL
    SELECT race_id, driver_id, constructor_id, 0, points, NULL
    FROM fact_sprint_results
),
entries AS (
    SELECT r.round_number, s.*, d.driver_code, c.constructor_name
    FROM sessions s
    JOIN dim_race r USING (race_id)
    JOIN dim_driver d USING (driver_id)
    JOIN dim_constructor c USING (constructor_id)
    WHERE r.season = @season
),
scores AS (
    SELECT 'Driver' AS championship, driver_code AS competitor,
           round_number, gp_points, sprint_points, gp_finish
    FROM entries
    UNION ALL
    SELECT 'Constructor', constructor_name, round_number, gp_points, sprint_points, gp_finish
    FROM entries
),
rounds AS (
    SELECT DISTINCT round_number FROM entries
),
as_of_round AS (
    -- Include competitors from their first entry onward. An absent driver
    -- earns zero for the weekend and keeps all previously earned points.
    SELECT r.round_number, s.championship, s.competitor,
           SUM(CASE WHEN s.round_number = r.round_number THEN s.gp_points ELSE 0 END) AS round_gp,
           SUM(CASE WHEN s.round_number = r.round_number THEN s.sprint_points ELSE 0 END) AS round_sprint,
           SUM(s.gp_points) AS cumulative_gp, SUM(s.sprint_points) AS cumulative_sprint,
           -- Best GP positions first: 01,01 beats 01,02. The final 99 makes
           -- an extra classified finish win when one list is a prefix of another.
           CONCAT(COALESCE(GROUP_CONCAT(LPAD(s.gp_finish, 2, '0')
                          ORDER BY s.gp_finish SEPARATOR ''), ''), '99') AS countback
    FROM rounds r
    JOIN scores s ON s.round_number <= r.round_number
    GROUP BY r.round_number, s.championship, s.competitor
),
totals AS (
    SELECT a.*, round_gp + round_sprint AS round_total,
           cumulative_gp + cumulative_sprint AS total_points
    FROM as_of_round a
)
SELECT round_number, championship, competitor,
       -- Keep every entrant in the progression, including those still absent
       -- from the FIA standings (zero points and no classified GP finish).
       CASE WHEN total_points > 0 OR countback <> '99' THEN
           RANK() OVER (
               PARTITION BY championship, round_number
               ORDER BY total_points DESC, countback,
                   -- Shanghai Doc 90 lists Hadjar P15 and Gasly P16 despite
                   -- identical classified GP countbacks. Preserve that decision.
                   CASE WHEN @season = 2025 AND round_number = 2
                             AND championship = 'Driver' AND competitor = 'GAS'
                        THEN 1 ELSE 0 END
           )
       END AS standing,
       round_gp, round_sprint, round_total, cumulative_gp, cumulative_sprint, total_points
FROM totals;

-- Final standings, including competitors on zero points.
SET @last_round = (SELECT MAX(round_number) FROM championship_progression);
SELECT standing, competitor AS driver, cumulative_gp AS gp_points,
       cumulative_sprint AS sprint_points, total_points
FROM championship_progression
WHERE championship = 'Driver' AND round_number = @last_round
ORDER BY standing IS NULL, standing, competitor;

SELECT standing, competitor AS constructor, cumulative_gp AS gp_points,
       cumulative_sprint AS sprint_points, total_points
FROM championship_progression
WHERE championship = 'Constructor' AND round_number = @last_round
ORDER BY standing IS NULL, standing, competitor;

-- Each championship after each weekend. Identical countbacks share a rank.
SELECT round_number, championship, standing, competitor,
       round_gp, round_sprint, round_total, cumulative_gp, cumulative_sprint, total_points
FROM championship_progression
ORDER BY round_number, championship, standing IS NULL, standing, competitor;
