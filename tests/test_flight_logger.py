from gcs.core.models import TelemetryData
from gcs.flight_logger.logger import FlightLogger


def test_create_database(tmp_path):
    db_path = tmp_path / "logs" / "test.db"
    logger = FlightLogger(db_path)

    assert db_path.is_file()
    assert logger.read_all() == []


def test_save_telemetry(tmp_path):
    logger = FlightLogger(tmp_path / "test.db")

    data = TelemetryData(
        connected=True,
        latitude=39.92,
        longitude=32.85,
        altitude_m=35.2,
        ground_speed_mps=8.4,
        battery_percent=85
    )

    logger.save(data)
    records = logger.read_all()

    assert len(records) == 1
    assert records[0]["connected"] == 1
    assert records[0]["latitude"] == 39.92
    assert records[0]["longitude"] == 32.85
    assert records[0]["altitude_m"] == 35.2
    assert records[0]["ground_speed_mps"] == 8.4
    assert records[0]["battery_percent"] == 85


def test_missing_values(tmp_path):
    logger = FlightLogger(tmp_path / "test.db")

    logger.save(TelemetryData())

    record = logger.read_all()[0]

    assert record["connected"] == 0
    assert record["latitude"] is None
    assert record["altitude_m"] is None
    assert record["battery_percent"] is None


def test_records_persist(tmp_path):
    db_path = tmp_path / "test.db"

    logger = FlightLogger(db_path)

    logger.save(TelemetryData(altitude_m=10))
    logger.save(TelemetryData(altitude_m=20))

    new_logger = FlightLogger(db_path)
    records = new_logger.read_all()

    assert len(records) == 2
    assert records[0]["altitude_m"] == 10
    assert records[1]["altitude_m"] == 20
