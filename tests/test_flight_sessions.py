
from gcs.core.models import TelemetryData
from gcs.flight_logger.logger import FlightLogger


def test_flight_sessions(tmp_path):

    logger = FlightLogger(tmp_path / "test.db")

    first_id = logger.start_flight("First flight")

    logger.save(TelemetryData(altitude_m=10))
    logger.save(TelemetryData(altitude_m=20))

    logger.end_flight()

    second_id = logger.start_flight("Second flight")

    logger.save(TelemetryData(altitude_m=50))

    logger.end_flight()

    first_records = logger.read_recent(first_id)
    second_records = logger.read_recent(second_id)

    assert first_id != second_id

    assert len(first_records) == 2
    assert len(second_records) == 1

    assert first_records[0]["altitude_m"] == 10
    assert second_records[0]["altitude_m"] == 50

    flights = logger.read_flights()

    assert len(flights) == 2

    assert all(
        flight["ended_at"] is not None
        for flight in flights
    )
