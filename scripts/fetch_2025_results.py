import pandas as pd
from source_2025 import RAW_DIR, fetch_pages, save_snapshot, SEASON

all_results = []
for race in fetch_pages("results", "Results"):
    for result in race.get("Results", []):
        driver = result["Driver"]
        constructor = result["Constructor"]

        fastest_lap = result.get("FastestLap", {})
        fastest_lap_time = fastest_lap.get("Time", {}).get("time")

        all_results.append({
            "season": SEASON,
            "round_number": int(race["round"]),
            "race_name": race["raceName"],
            "race_date": race["date"],
            "driver_code": driver.get("code"),
            "driver_number": int(driver["permanentNumber"])
                if driver.get("permanentNumber") else None,
            "first_name": driver["givenName"],
            "last_name": driver["familyName"],
            "driver_nationality": driver.get("nationality"),
            "constructor_name": constructor["name"],
            "constructor_nationality": constructor.get("nationality"),
            "grid_position": int(result["grid"])
                if result.get("grid") not in (None, "") else None,
            "finish_position": int(result["position"])
                if result.get("position") not in (None, "") else None,
            "points": float(result.get("points", 0)),
            "laps_completed": int(result.get("laps", 0)),
            "status": result.get("status"),
            "fastest_lap_time": fastest_lap_time,
        })

df = pd.DataFrame(all_results)

if df.empty:
    raise ValueError("No race results retrieved.")

output_file = RAW_DIR / "f1_2025_race_results.csv"
save_snapshot(df, output_file, 479)

print("\n--- Validation ---")
print(f"Rows retrieved: {len(df)}")
print(f"Distinct rounds: {df['round_number'].nunique()}")
print(f"Distinct drivers: {df['driver_code'].nunique()}")
print(f"Missing driver codes: {df['driver_code'].isna().sum()}")
print(f"Duplicate race-driver rows: "
      f"{df.duplicated(['round_number', 'driver_code']).sum()}")
print(f"Saved to: {output_file}")

print("\nRows per round:")
print(df.groupby("round_number").size().to_string())
