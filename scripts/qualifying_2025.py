import pandas as pd


def prepare_qualifying(frame):
    """Apply verified classification corrections before loading the raw results."""
    frame = frame.copy()
    keys = ["season", "round_number"]
    if frame.duplicated(keys + ["driver_code"]).any():
        raise ValueError("Duplicate qualifying entry for a driver and round")

    # Official classification: formula1.com/en/results/2025/races/1260/emilia-romagna/qualifying
    imola = frame["season"].eq(2025) & frame["round_number"].eq(7)
    nc = imola & frame["driver_code"].eq("TSU")
    frame.loc[imola & frame["driver_code"].eq("BEA"), "qualifying_position"] = 19
    frame.loc[nc, "qualifying_position"] = pd.NA

    for key, session in frame.loc[~nc].groupby(keys):
        ranks = sorted(session["qualifying_position"].tolist())
        if ranks != list(range(1, len(session) + 1)):
            raise ValueError(f"Missing, duplicate, or invalid qualifying position in {key}")
    return frame
