
import pandas as pd
from database_2025 import RAW, connect

csv_file = RAW / "f1_2025_sprint_results.csv"

df = pd.read_csv(csv_file)

print("Sprint rows to load:", len(df))

conn = connect()
cursor = conn.cursor()

try:
    cursor.execute(
        "SELECT race_id, round_number FROM dim_race WHERE season = 2025"
    )
    race_ids = {int(round_no): int(race_id)
                for race_id, round_no in cursor.fetchall()}

    cursor.execute("SELECT driver_id, driver_code FROM dim_driver")
    driver_ids = {code: int(driver_id)
                  for driver_id, code in cursor.fetchall()}

    cursor.execute(
        "SELECT constructor_id, constructor_name FROM dim_constructor"
    )
    constructor_ids = {name: int(constructor_id)
                       for constructor_id, name in cursor.fetchall()}

    rows = []

    for r in df.itertuples(index=False):
        if r.driver_code not in driver_ids:
            raise ValueError(f"Unknown driver code: {r.driver_code}")

        if r.constructor_name not in constructor_ids:
            raise ValueError(f"Unknown constructor: {r.constructor_name}")

        rows.append((
            race_ids[int(r.round_number)],
            driver_ids[r.driver_code],
            constructor_ids[r.constructor_name],
            int(r.grid_position) if pd.notna(r.grid_position) else None,
            int(r.finish_position) if pd.notna(r.finish_position) else None,
            float(r.points) if pd.notna(r.points) else 0.0,
            int(r.laps_completed) if pd.notna(r.laps_completed) else 0,
            r.status
        ))

    cursor.executemany(
        """
        INSERT INTO fact_sprint_results
            (race_id, driver_id, constructor_id, grid_position,
             finish_position, points, laps_completed, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            constructor_id = VALUES(constructor_id),
            grid_position = VALUES(grid_position),
            finish_position = VALUES(finish_position),
            points = VALUES(points),
            laps_completed = VALUES(laps_completed),
            status = VALUES(status)
        """,
        rows
    )

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM fact_sprint_results")
    print("Sprint records now in MySQL:", cursor.fetchone()[0])
    print("SUCCESS: sprint results loaded.")

except Exception:
    conn.rollback()
    raise

finally:
    cursor.close()
    conn.close()
