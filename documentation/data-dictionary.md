# Data model and metric dictionary

## Record grain and keys

| Table | One row per | Key fields and contents |
|---|---|---|
| `dim_race` | Season and round | `race_id`, season, round number, name, date and circuit ID |
| `dim_circuit` | Circuit reference | `circuit_id`, circuit reference, name, country and locality |
| `dim_driver` | Driver code | `driver_id`, code, number, first name, last name and nationality |
| `dim_constructor` | Constructor name | `constructor_id`, name and nationality |
| `fact_race_results` | Driver and GP | Race, driver and constructor IDs, starting grid, result position, points, laps, status and fastest lap time |
| `fact_qualifying` | Driver and GP qualifying session | Race, driver and constructor IDs, numeric position and Q1/Q2/Q3 times |
| `fact_sprint_results` | Driver and sprint | Race, driver and constructor IDs, grid, result position, points, laps and status |

```mermaid
erDiagram
    dim_circuit ||--o{ dim_race : hosts
    dim_race ||--o{ fact_race_results : has
    dim_driver ||--o{ fact_race_results : enters
    dim_constructor ||--o{ fact_race_results : fields
    dim_race ||--o{ fact_qualifying : has
    dim_driver ||--o{ fact_qualifying : enters
    dim_constructor ||--o{ fact_qualifying : fields
    dim_race ||--o{ fact_sprint_results : has
    dim_driver ||--o{ fact_sprint_results : enters
    dim_constructor ||--o{ fact_sprint_results : fields
```

The diagram shows populated tables. The SQL schema also defines empty lap and pit-stop tables. Constructor identity belongs on the session entry so a mid-season transfer preserves the points awarded to each team. [Physical schema](../sql/01_create_tables.sql)

## Analytical views

| View | Grain | Analysis |
|---|---|---|
| `vw_driver_standings`, `vw_constructor_standings` | Competitor after the last loaded round | GP, sprint and combined points with championship rank |
| `vw_championship_progression` | Championship, competitor and round | Weekend scores, cumulative totals and post-weekend rank |
| `vw_driver_performance` | Driver-season | Starts, wins, podiums, rates, average finish and qualifying performance |
| `vw_race_performance` | GP result | Finish status, grid recovery and optional qualifying position |
| `vw_qualifying_performance` | Qualifying entrant | Session times, position, NC label and optional GP result |
| `vw_sprint_performance` | Sprint result | Sprint points and grid-to-finish movement |

## Metric conventions

- **Points.** Aggregate GP and sprint facts separately before adding them. The same points can be grouped by driver or constructor. Adding the two championships together would count every point twice.
- **Progression.** Accumulate points through the end of each round. Drivers enter the progression at their first appearance. A missing weekend carries previous points forward. Rank can be null for an entrant whom the FIA had not yet ranked. The 2025 countback includes the published Shanghai ordering of Hadjar and Gasly.
- **Start and completed finish.** A GP start excludes the status `Did not start`. Completed-finish metrics use `Finished` and `Lapped`. The numeric result order also covers some retired or disqualified drivers and should be interpreted with status.
- **Win and podium rates.** Divide GP wins or podiums by GP starts. **Retirement percentage** counts records with status `Retired` per GP start. **Sprint share** divides sprint points by championship points and is blank for a zero-point total.
- **Recovery.** Average positions gained uses positive grid position minus completed finish. Qualifying-to-finish gain uses the qualifying position for that same driver and round. Grid penalties can cause the two measures to differ.
- **Qualifying.** A missing Q2 or Q3 time may mean the driver did not advance. At Imola the loader corrects Bearman to P19 and stores Tsunoda’s NC as a null position. Spain’s Stroll qualified and withdrew before the GP. São Paulo’s Bortoleto raced after missing qualifying. Session-specific views preserve those appearances.
- **Consistency and correlation.** The notebook ranks consistency by sample standard deviation among drivers with at least 12 completed GPs. Its Spearman statistic uses individual qualifying–finish pairs. The Power BI scatter plot groups by driver, so its points represent driver averages.

See the [view definitions](../sql/03_analytical_views.sql) and [analysis notebook](../notebooks/f1_2025_exploratory_analysis.ipynb) for the executable calculations.
