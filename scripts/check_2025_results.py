
import pandas as pd
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
file_path = project_root / "data" / "raw" / "f1_2025_race_results.csv"

df = pd.read_csv(file_path)

# Show how many results were returned for each round
counts = df.groupby(["round_number", "race_name"]).size()
print("Rounds with fewer than 20 results:")
print(counts[counts < 20].to_string())

# Show all drivers returned for round 9
print("\nDrivers returned for round 9:")
round_9 = df[df["round_number"] == 9]
print(round_9[["driver_code", "first_name", "last_name",
               "constructor_name", "finish_position", "status"]]
      .to_string(index=False))

# Check for missing positions or statuses
print("\nMissing finish positions:", df["finish_position"].isna().sum())
print("Missing statuses:", df["status"].isna().sum())
