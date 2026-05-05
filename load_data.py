import sqlite3
from pathlib import Path
from typing import Dict

import pandas as pd

from config import DATA_RAW_DIR
from config import DB_PATH


CSV_TABLES: Dict[str, str] = {
    "participants.csv": "participants",
    "surveys.csv": "surveys",
    "scales_description.csv": "scales_description",
    "hrv_measurements.csv": "hrv_measurements",
    "wearables.csv": "wearables",
    "weather.csv": "weather",
    "sleep.csv": "sleep",
    "blood_pressure.csv": "blood_pressure",
    "heart_rate.csv": "heart_rate",
}

LARGE_FILES = {"heart_rate.csv"}


def normalize_column_name(column_name: str) -> str:
    return (
        column_name.strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
        .replace("(", "")
        .replace(")", "")
        .replace("%", "percent")
    )


def normalize_columns(dataframe: pd.DataFrame) -> pd.DataFrame:
    dataframe.columns = [normalize_column_name(column_name) for column_name in dataframe.columns]
    return dataframe


def load_small_csv(connection: sqlite3.Connection, filepath: Path, table_name: str) -> None:
    dataframe = pd.read_csv(filepath)
    dataframe = normalize_columns(dataframe)
    dataframe.to_sql(table_name, connection, if_exists="replace", index=False)


def load_large_csv(
    connection: sqlite3.Connection,
    filepath: Path,
    table_name: str,
    chunksize: int = 50000,
) -> None:
    is_first_chunk = True

    for dataframe in pd.read_csv(filepath, chunksize=chunksize):
        dataframe = normalize_columns(dataframe)
        dataframe.to_sql(
            table_name,
            connection,
            if_exists="replace" if is_first_chunk else "append",
            index=False,
        )
        is_first_chunk = False


def create_indexes(connection: sqlite3.Connection) -> None:
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_participants_user_code ON participants(user_code);",
        "CREATE INDEX IF NOT EXISTS idx_surveys_user_code ON surveys(user_code);",
        "CREATE INDEX IF NOT EXISTS idx_surveys_scale ON surveys(scale);",
        "CREATE INDEX IF NOT EXISTS idx_hrv_user_code ON hrv_measurements(user_code);",
        "CREATE INDEX IF NOT EXISTS idx_hrv_measurement_datetime ON hrv_measurements(measurement_datetime);",
        "CREATE INDEX IF NOT EXISTS idx_wearables_user_day ON wearables(user_code, day);",
        "CREATE INDEX IF NOT EXISTS idx_weather_user_day ON weather(user_code, day);",
        "CREATE INDEX IF NOT EXISTS idx_sleep_user_day ON sleep(user_code, day);",
        "CREATE INDEX IF NOT EXISTS idx_blood_pressure_user_code ON blood_pressure(user_code);",
        "CREATE INDEX IF NOT EXISTS idx_heart_rate_user_datetime ON heart_rate(user_code, datetime);",
    ]

    for index_query in indexes:
        connection.execute(index_query)


def load_csv_files(connection: sqlite3.Connection) -> None:
    for filename, table_name in CSV_TABLES.items():
        filepath = DATA_RAW_DIR / filename

        if not filepath.exists():
            raise FileNotFoundError(f"CSV file not found: {filepath}")

        print(f"Loading {filename} into {table_name}...")

        if filename in LARGE_FILES:
            load_large_csv(connection, filepath, table_name)
        else:
            load_small_csv(connection, filepath, table_name)


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists():
        DB_PATH.unlink()

    connection = sqlite3.connect(DB_PATH)

    try:
        load_csv_files(connection)
        create_indexes(connection)
        connection.commit()
    finally:
        connection.close()

    print(f"SQLite database created: {DB_PATH}")


if __name__ == "__main__":
    main()