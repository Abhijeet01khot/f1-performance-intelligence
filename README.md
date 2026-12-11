# F1 Performance Intelligence · 2025

How did Lando Norris win by two points while McLaren won by 364? This project follows 24 Grands Prix and six sprints from the Jolpica API through Python, MySQL, a Jupyter notebook and a seven-page Power BI report.

![2025 season overview showing driver and constructor standings](screenshots/season-overview.png)

## Season findings

- **The title changed hands in Mexico City.** Norris entered 14 points behind Oscar Piastri and left one point ahead. Against Max Verstappen, Norris gained five points across the Grands Prix and conceded three across the sprints, finishing 423–421.
- **McLaren had two title contenders.** Norris contributed 423 points and Piastri 410. Their combined 833 beat Mercedes’s 469.
- **Qualifying explained part of the finishing order.** Across 418 eligible driver–race pairs, qualifying and finish had a Spearman rank correlation of 0.775. Only 58.9% finished within two positions of where they qualified. This comparison covers completed races and reflects differences between cars as well as drivers.

Read the [12 findings and limitations](reports/2025-season-findings.md), explore the [executed notebook](notebooks/f1_2025_exploratory_analysis.ipynb), or download the [interactive Power BI report](F1_Performance_Intelligence_2025.pbix).

## From race results to the dashboard

```mermaid
flowchart LR
    API[Jolpica F1 API] --> CSV[Four raw CSV snapshots]
    CSV --> ETL[Python cleaning and loading]
    ETL --> DB[(MySQL dimensions and facts)]
    DB --> Views[Seven analytical views]
    Views --> EDA[Jupyter analysis]
    DB --> PBI[Power BI model and DAX]
    Views -. reconciliation .-> PBI
```

The dashboard covers season standings, constructors, drivers, qualifying, championship progression, race weekends and sprints. The notebook examines title swings, qualifying conversion, consistency and sprint contribution. [Dashboard gallery](documentation/dashboard.md) · [Schema and metric dictionary](documentation/data-dictionary.md)

## Reproduce the analysis

The tested environment uses Windows PowerShell, Python 3.14, MySQL Server and client 8.0, and Power BI Desktop. Run the commands from the repository root. The SQL examples assume a local server on port 3306 and a MySQL account named `root`; substitute your own account if needed.

**1. Create the Python environment.**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**2. Configure the local MySQL client and create the schema.** Enter the password at the prompt. The notebook reads the `f1audit` login path. Schema creation requires permission to create the database and its tables and views.

```powershell
mysql_config_editor set --login-path=f1audit --host=127.0.0.1 --port=3306 --user=root --password
Get-Content -Raw sql/01_create_tables.sql | mysql --login-path=f1audit
```

**3. Load the included snapshots.** The main loader populates dimensions, GP results and qualifying. The sprint loader uses those dimensions. Both prompt for a MySQL password independently of the CLI login path. Set `$env:F1_MYSQL_USER` if your loader account differs from the default `root`.

```powershell
.\.venv\Scripts\python.exe scripts/load_2025_data.py
.\.venv\Scripts\python.exe scripts/load_2025_sprints.py
Get-Content -Raw sql/03_analytical_views.sql | mysql --login-path=f1audit
```

To repeat the API extraction, run the four fetch scripts **before** the loaders. They read the schedule, GP, qualifying and sprint endpoints and replace each validated snapshot in `data/raw`. Set `F1_RAW_DIR` to use a separate directory for extraction and loading. [Jolpica F1 API](https://api.jolpi.ca/ergast/f1/2025/races.json)

```powershell
foreach ($dataset in 'schedule','results','qualifying','sprints') {
    .\.venv\Scripts\python.exe "scripts/fetch_2025_$dataset.py"
    if ($LASTEXITCODE) { throw "Extraction failed for $dataset" }
}
```

**4. Verify and explore.** The first query should return 21 drivers, 2,424 GP points, 216 sprint points and 2,640 total points. Script 02 returns the driver standings, constructor standings and round-by-round progression. In Jupyter, select the project Python kernel and run all cells.

```powershell
mysql --login-path=f1audit -D f1_performance_intelligence -e "SELECT COUNT(*), SUM(gp_points), SUM(sprint_points), SUM(total_points) FROM vw_driver_standings"
Get-Content -Raw sql/02_championship_standings.sql | mysql --login-path=f1audit
.\.venv\Scripts\jupyter-notebook.exe notebooks/f1_2025_exploratory_analysis.ipynb
```

Open the PBIX in Power BI Desktop to explore its saved data. To refresh, configure the local MySQL connection under **File → Options and settings → Data source settings**, enter your database credentials and select **Refresh**. Desktop uses its own data-source credentials.

## Validation and scope

The clean-build test loaded the snapshots twice and checked all tables and analytical views against the verified database. All 738 progression rows reproduced the baseline, including seven unranked driver-round entries. Official standings supplied the rank and points benchmarks. The saved notebook and refreshed Power BI measures were checked independently against MySQL. Lap times by lap, tyre strategy and pit-stop efficiency remain outside this dataset. [QA report](reports/2025-pipeline-qa.md) · [Official driver standings](https://www.formula1.com/en/results/2025/drivers) · [Official constructor standings](https://www.formula1.com/en/results/2025/team)
