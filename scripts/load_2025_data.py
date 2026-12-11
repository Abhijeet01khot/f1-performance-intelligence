
import pandas as pd
from database_2025 import RAW, connect
from qualifying_2025 import prepare_qualifying

schedule = pd.read_csv(RAW / "f1_2025_schedule.csv")
results = pd.read_csv(RAW / "f1_2025_race_results.csv")
qualifying = pd.read_csv(RAW / "f1_2025_qualifying.csv")
qualifying = prepare_qualifying(qualifying)

print("CSV files loaded successfully.")
print(f"Schedule: {len(schedule)} rows")
print(f"Race results: {len(results)} rows")
print(f"Qualifying: {len(qualifying)} rows")

# Connect to MySQL
conn = connect()
cursor = conn.cursor()

try:
    # 1. Circuits
    circuits = schedule[
        ["circuit_ref", "circuit_name", "country", "locality"]
    ].drop_duplicates("circuit_ref")

    cursor.executemany(
        """
        INSERT INTO dim_circuit
            (circuit_ref, circuit_name, country, locality)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            circuit_name = VALUES(circuit_name),
            country = VALUES(country),
            locality = VALUES(locality)
        """,
        [
            (
                r.circuit_ref,
                r.circuit_name,
                r.country,
                r.locality
            )
            for r in circuits.itertuples(index=False)
        ]
    )

    # 2. Drivers
    drivers = results[
        ["driver_code", "driver_number", "first_name",
         "last_name", "driver_nationality"]
    ].drop_duplicates("driver_code")

    cursor.executemany(
        """
        INSERT INTO dim_driver
            (driver_code, driver_number, first_name, last_name, nationality)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            driver_number = VALUES(driver_number),
            first_name = VALUES(first_name),
            last_name = VALUES(last_name),
            nationality = VALUES(nationality)
        """,
        [
            (
                r.driver_code,
                int(r.driver_number) if pd.notna(r.driver_number) else None,
                r.first_name,
                r.last_name,
                r.driver_nationality
            )
            for r in drivers.itertuples(index=False)
        ]
    )

    # 3. Constructors
    constructors = results[
        ["constructor_name", "constructor_nationality"]
    ].drop_duplicates("constructor_name")

    cursor.executemany(
        """
        INSERT INTO dim_constructor (constructor_name, nationality)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE
            nationality = VALUES(nationality)
        """,
        [
            (r.constructor_name, r.constructor_nationality)
            for r in constructors.itertuples(index=False)
        ]
    )

    # Look up IDs created by MySQL
    cursor.execute("SELECT circuit_id, circuit_ref FROM dim_circuit")
    circuit_ids = {ref: cid for cid, ref in cursor.fetchall()}

    cursor.execute("SELECT driver_id, driver_code FROM dim_driver")
    driver_ids = {code: did for did, code in cursor.fetchall()}

    cursor.execute("SELECT constructor_id, constructor_name FROM dim_constructor")
    constructor_ids = {name: cid for cid, name in cursor.fetchall()}

    # 4. Races
    race_rows = []
    for r in schedule.itertuples(index=False):
        race_rows.append(
            (
                int(r.season),
                int(r.round_number),
                r.race_name,
                r.race_date,
                circuit_ids[r.circuit_ref]
            )
        )

    cursor.executemany(
        """
        INSERT INTO dim_race
            (season, round_number, race_name, race_date, circuit_id)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            race_name = VALUES(race_name),
            race_date = VALUES(race_date),
            circuit_id = VALUES(circuit_id)
        """,
        race_rows
    )

    cursor.execute(
        "SELECT race_id, round_number FROM dim_race WHERE season = 2025"
    )
    race_ids = {round_number: race_id for race_id, round_number in cursor.fetchall()}

    # 5. Race results
    result_rows = []
    for r in results.itertuples(index=False):
        result_rows.append(
            (
                race_ids[int(r.round_number)],
                driver_ids[r.driver_code],
                constructor_ids[r.constructor_name],
                int(r.grid_position) if pd.notna(r.grid_position) else None,
                int(r.finish_position) if pd.notna(r.finish_position) else None,
                float(r.points) if pd.notna(r.points) else 0.0,
                int(r.laps_completed) if pd.notna(r.laps_completed) else 0,
                r.status,
                r.fastest_lap_time if pd.notna(r.fastest_lap_time) else None
            )
        )

    cursor.executemany(
        """
        INSERT INTO fact_race_results
            (race_id, driver_id, constructor_id, grid_position,
             finish_position, points, laps_completed, status, fastest_lap_time)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            constructor_id = VALUES(constructor_id),
            grid_position = VALUES(grid_position),
            finish_position = VALUES(finish_position),
            points = VALUES(points),
            laps_completed = VALUES(laps_completed),
            status = VALUES(status),
            fastest_lap_time = VALUES(fastest_lap_time)
        """,
        result_rows
    )

    # 6. Qualifying results
    qualifying_rows = []
    for r in qualifying.itertuples(index=False):
        qualifying_rows.append(
            (
                race_ids[int(r.round_number)],
                driver_ids[r.driver_code],
                constructor_ids[r.constructor_name],
                int(r.qualifying_position) if pd.notna(r.qualifying_position) else None,
                r.q1_time if pd.notna(r.q1_time) else None,
                r.q2_time if pd.notna(r.q2_time) else None,
                r.q3_time if pd.notna(r.q3_time) else None
            )
        )

    cursor.executemany(
        """
        INSERT INTO fact_qualifying
            (race_id, driver_id, constructor_id, position, q1_time, q2_time, q3_time)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            constructor_id = VALUES(constructor_id),
            position = VALUES(position),
            q1_time = VALUES(q1_time),
            q2_time = VALUES(q2_time),
            q3_time = VALUES(q3_time)
        """,
        qualifying_rows
    )

    conn.commit()
    print("\nSUCCESS: 2025 data loaded into MySQL.")

except Exception:
    conn.rollback()
    raise

finally:
    cursor.close()
    conn.close()

print("Database connection closed.")
