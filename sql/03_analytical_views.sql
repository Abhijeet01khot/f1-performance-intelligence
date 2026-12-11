-- MySQL 8. Analytical views for the verified 2025 season.
USE f1_performance_intelligence;

-- One competitor per championship per completed weekend.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_championship_progression AS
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
    WHERE r.season = 2025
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
SELECT 2025 AS season, round_number, championship, competitor,
       -- Keep every entrant in the progression, including those still absent
       -- from the FIA standings (zero points and no classified GP finish).
       CASE WHEN total_points > 0 OR countback <> '99' THEN
           RANK() OVER (
               PARTITION BY championship, round_number
               ORDER BY total_points DESC, countback,
                   -- Shanghai Doc 90 lists Hadjar P15 and Gasly P16 despite
                   -- identical classified GP countbacks. Preserve that decision.
                   CASE WHEN round_number = 2
                             AND championship = 'Driver' AND competitor = 'GAS'
                        THEN 1 ELSE 0 END
           )
       END AS standing,
       round_gp, round_sprint, round_total, cumulative_gp, cumulative_sprint, total_points
FROM totals;

-- One row per driver or constructor after the latest loaded weekend.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_driver_standings AS
SELECT season, standing, competitor AS driver_code, cumulative_gp AS gp_points,
       cumulative_sprint AS sprint_points, total_points
FROM vw_championship_progression
WHERE championship = 'Driver'
  AND round_number = (SELECT MAX(round_number) FROM vw_championship_progression);

CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_constructor_standings AS
SELECT season, standing, competitor AS constructor_name, cumulative_gp AS gp_points,
       cumulative_sprint AS sprint_points, total_points
FROM vw_championship_progression
WHERE championship = 'Constructor'
  AND round_number = (SELECT MAX(round_number) FROM vw_championship_progression);

-- One row per GP result. A positive gain means the driver finished ahead of grid.
-- Use Finished/Lapped rows for finish-based comparisons. Keep the raw result too.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_race_performance AS
SELECT r.season, r.round_number, r.race_name, f.race_id, f.driver_id, d.driver_code,
       f.constructor_id, c.constructor_name, f.grid_position, f.finish_position,
       f.status, f.points AS gp_points, f.laps_completed, f.fastest_lap_time,
       f.status <> 'Did not start' AS started,
       CASE WHEN f.status IN ('Finished','Lapped') THEN f.finish_position END AS completed_finish_position,
       CASE WHEN f.status IN ('Finished','Lapped') AND f.grid_position > 0
            THEN f.grid_position - f.finish_position END AS positions_gained,
       q.qualifying_id IS NOT NULL AS has_qualifying_entry, q.position AS qualifying_position
FROM fact_race_results f
JOIN dim_race r USING (race_id)
JOIN dim_driver d USING (driver_id)
JOIN dim_constructor c USING (constructor_id)
LEFT JOIN fact_qualifying q ON q.race_id = f.race_id AND q.driver_id = f.driver_id
WHERE r.season = 2025;

-- One row per qualifying entrant, including withdrawals before the GP.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_qualifying_performance AS
SELECT r.season, r.round_number, r.race_name, q.race_id, q.driver_id, d.driver_code,
       q.constructor_id, c.constructor_name, q.position AS qualifying_position,
       COALESCE(CAST(q.position AS CHAR), 'NC') AS qualifying_position_label,
       q.q1_time, q.q2_time, q.q3_time, f.result_id IS NOT NULL AS has_race_result,
       f.grid_position, f.finish_position, f.status AS race_status
FROM fact_qualifying q
JOIN dim_race r USING (race_id)
JOIN dim_driver d USING (driver_id)
JOIN dim_constructor c USING (constructor_id)
LEFT JOIN fact_race_results f ON f.race_id = q.race_id AND f.driver_id = q.driver_id
WHERE r.season = 2025;

CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_sprint_performance AS
SELECT r.season, r.round_number, r.race_name, f.race_id, f.driver_id, d.driver_code,
       f.constructor_id, c.constructor_name, f.grid_position, f.finish_position,
       f.status, f.laps_completed, f.points AS sprint_points,
       CASE WHEN f.status IN ('Finished','Lapped') AND f.grid_position > 0
            THEN f.grid_position - f.finish_position END AS positions_gained
FROM fact_sprint_results f
JOIN dim_race r USING (race_id)
JOIN dim_driver d USING (driver_id)
JOIN dim_constructor c USING (constructor_id)
WHERE r.season = 2025;

-- Aggregate sessions separately so a missing race or an NC cannot drop a driver
-- or multiply points. Rates are fractions of GP starts, including retirements.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW vw_driver_performance AS
WITH races AS (
    SELECT driver_code, COUNT(*) AS gp_entries, SUM(started) AS gp_starts,
           COUNT(completed_finish_position) AS completed_finishes,
           SUM(CASE WHEN completed_finish_position = 1 THEN 1 ELSE 0 END) AS wins,
           SUM(CASE WHEN completed_finish_position <= 3 THEN 1 ELSE 0 END) AS podiums,
           AVG(completed_finish_position) AS avg_finish,
           AVG(positions_gained) AS avg_positions_gained
    FROM vw_race_performance GROUP BY driver_code
), qualifying AS (
    SELECT driver_code, COUNT(*) AS qualifying_entries,
           COUNT(qualifying_position) AS ranked_qualifying_entries,
           AVG(qualifying_position) AS avg_qualifying_position
    FROM vw_qualifying_performance GROUP BY driver_code
)
SELECT s.*, r.gp_entries, r.gp_starts, r.completed_finishes, r.wins, r.podiums,
       r.wins / NULLIF(r.gp_starts, 0) AS win_rate,
       r.podiums / NULLIF(r.gp_starts, 0) AS podium_rate, r.avg_finish, r.avg_positions_gained,
       q.qualifying_entries, q.ranked_qualifying_entries, q.avg_qualifying_position
FROM vw_driver_standings s
LEFT JOIN races r USING (driver_code)
LEFT JOIN qualifying q USING (driver_code);
