import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing

from gcs.core.models import TelemetryData


class FlightLogger:

    def __init__(self, db_path="logs/flight.db"):
        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS telemetry (
                    id INTEGER PRIMARY KEY,
                    recorded_at TEXT NOT NULL,
                    connected INTEGER NOT NULL,
                    latitude REAL,
                    longitude REAL,
                    altitude_m REAL,
                    ground_speed_mps REAL,
                    battery_percent REAL
                )
            """)
            conn.commit()

    def save(self, data: TelemetryData):

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("""
                INSERT INTO telemetry (
                    recorded_at,
                    connected,
                    latitude,
                    longitude,
                    altitude_m,
                    ground_speed_mps,
                    battery_percent
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now(timezone.utc).isoformat(),
                int(data.connected),
                data.latitude,
                data.longitude,
                data.altitude_m,
                data.ground_speed_mps,
                data.battery_percent
            ))

            conn.commit()

    def read_all(self):

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row

            return [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM telemetry ORDER BY id"
                )
            ]
