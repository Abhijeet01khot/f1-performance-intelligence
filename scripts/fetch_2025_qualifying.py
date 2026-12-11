import pandas as pd
from source_2025 import RAW_DIR, fetch_pages, save_snapshot, SEASON

all_rows = []
for race in fetch_pages("qualifying", "QualifyingResults"):
    for result in race.get("QualifyingResults", []):
        driver = result["Driver"]
        constructor = result["Constructor"]

        all_rows.append({
            "season": SEASON,
            "round_number": int(race["round"]),
            "race_name": race["raceName"],
            "race_date": race["date"],
            "driver_code": driver.get("code"),
            "driver_number": int(driver["permanentNumber"])
                if driver.get("permanentNumber") else None,
            "first_name": driver["givenName"],
            "last_name": driver["familyName"],
            "constructor_name": constructor["name"],
            "qualifying_position": int(result["position"]),
            "q1_time": result.get("Q1"),
            "q2_time": result.get("Q2"),
            "q3_time": result.get("Q3"),
        })

df = pd.DataFrame(all_rows)

if df.empty:
    raise ValueError("No qualifying results retrieved.")

output_file = RAW_DIR / "f1_2025_qualifying.csv"
save_snapshot(df, output_file, 479)

print("\n--- Validation ---")
print(f"Rows retrieved: {len(df)}")
print(f"Distinct rounds: {df['round_number'].nunique()}")
print(f"Distinct drivers: {df['driver_code'].nunique()}")
print(f"Missing driver codes: {df['driver_code'].isna().sum()}")
print(
    "Duplicate race-driver rows:",
    df.duplicated(["round_number", "driver_code"]).sum()
)
print(f"Saved to: {output_file}")

print("\nRows per round:")
print(df.groupby("round_number").size().to_string())
