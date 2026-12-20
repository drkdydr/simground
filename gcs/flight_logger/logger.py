
import sqlite3
from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone

from gcs.core.models import TelemetryData


class FlightLogger:

    def __init__(self, db_path="logs/flight.db"):

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        self.active_flight_id = None

        with closing(self.connect()) as conn:

            conn.execute("BEGIN IMMEDIATE")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS flights (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    ended_at TEXT
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS telemetry (
                    id INTEGER PRIMARY KEY,
                    flight_id INTEGER REFERENCES flights(id),
                    recorded_at TEXT NOT NULL,
                    connected INTEGER NOT NULL,
                    latitude REAL,
                    longitude REAL,
                    altitude_m REAL,
                    ground_speed_mps REAL,
                    battery_percent REAL
                )
            """)

            columns = [
                row["name"]
                for row in conn.execute(
                    "PRAGMA table_info(telemetry)"
                )
            ]

            if "flight_id" not in columns:
                conn.execute("""
                    ALTER TABLE telemetry
                    ADD COLUMN flight_id INTEGER
                    REFERENCES flights(id)
                """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS telemetry_flight_idx
                ON telemetry(flight_id, id)
            """)

            conn.commit()

    def connect(self):

        conn = sqlite3.connect(
            self.db_path, timeout=0.25
        )

        conn.row_factory = sqlite3.Row

        conn.execute("PRAGMA foreign_keys = ON")

        return conn

    def start_flight(self, name):

        if self.active_flight_id is not None:
            raise RuntimeError("A flight is already active")

        with closing(self.connect()) as conn:

            cursor = conn.execute("""
                INSERT INTO flights (name, started_at)
                VALUES (?, ?)
            """, (
                name,
                datetime.now(timezone.utc).isoformat()
            ))

            flight_id = cursor.lastrowid

            conn.commit()

        self.active_flight_id = flight_id

        return flight_id

    def end_flight(self):

        if self.active_flight_id is None:
            raise RuntimeError("No active flight")

        with closing(self.connect()) as conn:

            conn.execute("""
                UPDATE flights
                SET ended_at = ?
                WHERE id = ?
            """, (
                datetime.now(timezone.utc).isoformat(),
                self.active_flight_id
            ))

            conn.commit()

        self.active_flight_id = None

    def save(self, data: TelemetryData):

        with closing(self.connect()) as conn:

            conn.execute("""
                INSERT INTO telemetry (
                    flight_id,
                    recorded_at,
                    connected,
                    latitude,
                    longitude,
                    altitude_m,
                    ground_speed_mps,
                    battery_percent
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.active_flight_id,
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

        with closing(self.connect()) as conn:

            return [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM telemetry ORDER BY id"
                )
            ]

    def read_flights(self):

        with closing(self.connect()) as conn:

            return [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM flights ORDER BY id DESC"
                )
            ]

    def read_recent(self, flight_id=None, limit=200):

        with closing(self.connect()) as conn:

            if flight_id is None:

                cursor = conn.execute("""
                    SELECT * FROM telemetry
                    ORDER BY id DESC LIMIT ?
                """, (limit,))

            else:

                cursor = conn.execute("""
                    SELECT * FROM telemetry
                    WHERE flight_id = ?
                    ORDER BY id DESC LIMIT ?
                """, (flight_id, limit))

            records = [dict(row) for row in cursor]

            records.reverse()

            return records

    def read_flight(self, flight_id):

        with closing(self.connect()) as conn:

            cursor = conn.execute("""
                SELECT * FROM telemetry
                WHERE flight_id = ?
                ORDER BY id
            """, (flight_id,))

            return [dict(row) for row in cursor]
