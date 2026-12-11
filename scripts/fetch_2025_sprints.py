import pandas as pd
from source_2025 import RAW_DIR, fetch_pages, save_snapshot, SEASON

all_rows = []
for race in fetch_pages("sprint", "SprintResults"):
    for result in race.get("SprintResults", []):
        driver = result["Driver"]
        constructor = result["Constructor"]

        all_rows.append({
            "season": SEASON,
            "round_number": int(race["round"]),
            "race_name": race["raceName"],
            "driver_code": driver.get("code"),
            "first_name": driver["givenName"],
            "last_name": driver["familyName"],
            "constructor_name": constructor["name"],
            "grid_position": int(result["grid"])
                if result.get("grid") not in (None, "") else None,
            "finish_position": int(result["position"])
                if result.get("position") not in (None, "") else None,
            "points": float(result.get("points", 0)),
            "laps_completed": int(result.get("laps", 0)),
            "status": result.get("status"),
        })

df = pd.DataFrame(all_rows)

if df.empty:
    raise ValueError(
        "No sprint results were returned. Check the API response "
        "before proceeding."
    )

output_file = RAW_DIR / "f1_2025_sprint_results.csv"
save_snapshot(df, output_file, 120)

print("\n--- Sprint data validation ---")
print("Sprint result rows:", len(df))
print("Sprint rounds:", df["round_number"].nunique())
print("Distinct drivers:", df["driver_code"].nunique())
print(
    "Duplicate round-driver rows:",
    df.duplicated(["round_number", "driver_code"]).sum()
)
print("Total sprint points:", df["points"].sum())
print("Saved to:", output_file)

print("\nRows per sprint round:")
print(df.groupby(["round_number", "race_name"]).size().to_string())
