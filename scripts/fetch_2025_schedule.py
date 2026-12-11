import pandas as pd
from source_2025 import RAW_DIR, fetch_pages, save_snapshot

races = fetch_pages("races")
df = pd.DataFrame([
    {
        "season": int(race["season"]),
        "round_number": int(race["round"]),
        "race_name": race["raceName"],
        "race_date": race["date"],
        "circuit_ref": race["Circuit"]["circuitId"],
        "circuit_name": race["Circuit"]["circuitName"],
        "country": race["Circuit"]["Location"]["country"],
        "locality": race["Circuit"]["Location"]["locality"],
    }
    for race in races
])

output_file = RAW_DIR / "f1_2025_schedule.csv"
save_snapshot(df, output_file, 24)

print(f"Races retrieved: {len(df)}")
print(f"Rounds: {df['round_number'].min()} to {df['round_number'].max()}")
print(f"Saved to: {output_file}")
print()
print(df[["round_number", "race_name", "race_date", "country"]].to_string(index=False))
