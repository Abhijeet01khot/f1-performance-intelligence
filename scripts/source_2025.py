import os
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


SEASON = 2025
RAW_DIR = Path(os.environ.get("F1_RAW_DIR", Path(__file__).resolve().parents[1] / "data" / "raw"))


def fetch_pages(endpoint, result_key=None):
    """Yield race fragments. A page boundary can split one race's results."""
    offset = 0
    retry = Retry(total=5, backoff_factor=2, status_forcelist=(429, 500, 502, 503, 504))
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        while True:
            response = session.get(
                f"https://api.jolpi.ca/ergast/f1/{SEASON}/{endpoint}.json",
                params={"limit": 100, "offset": offset}, timeout=30,
            )
            response.raise_for_status()
            data = response.json()["MRData"]
            races = data["RaceTable"]["Races"]
            count = sum(len(r[result_key]) for r in races) if result_key else len(races)
            if not count or int(data["offset"]) != offset:
                raise ValueError(f"Incomplete {endpoint} page at offset {offset}")
            yield from races
            offset += count
            if offset >= int(data["total"]):
                break


def save_snapshot(frame, path, expected_rows):
    keys = ["round_number", "driver_code"] if "driver_code" in frame else ["round_number"]
    if len(frame) != expected_rows or frame[keys].isna().any().any() or frame.duplicated(keys).any():
        raise ValueError(f"Unexpected 2025 coverage or duplicate keys for {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp") as handle:
        temporary = Path(handle.name)
    try:
        frame.to_csv(temporary, index=False)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
