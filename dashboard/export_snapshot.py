"""Rebuild the bundled snapshot from the project's cleaned CSV files."""

from pathlib import Path

import pandas as pd

from data_access import COLUMNS, DASHBOARD_DIR

SOURCE = DASHBOARD_DIR.parent / "data" / "cleaned"
TARGET = DASHBOARD_DIR / "data"


def main() -> None:
    frames = {
        table: pd.read_csv(SOURCE / f"{table}.csv", usecols=fields)
        for table, fields in COLUMNS.items()
    }
    TARGET.mkdir(parents=True, exist_ok=True)
    for table, frame in frames.items():
        frame.to_csv(
            TARGET / f"{table}.csv.gz",
            index=False,
            compression={"method": "gzip", "mtime": 0},
        )
    print(f"Updated {len(frames)} dashboard tables in {TARGET}")


if __name__ == "__main__":
    main()
