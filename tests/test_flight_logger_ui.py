
from gcs.core.models import TelemetryData
from gcs.flight_logger.logger import FlightLogger
from gcs.flight_logger.widget import FlightLogWidget


def test_live_refresh(qtbot, tmp_path):

    widget = FlightLogWidget(
        log_dir=tmp_path,
        refresh_ms=50
    )

    qtbot.addWidget(widget)

    widget.show()

    assert widget.table.rowCount() == 0

    logger = FlightLogger(tmp_path / "demo.db")

    logger.start_flight("UI Test")

    logger.save(TelemetryData(altitude_m=35.2))

    qtbot.waitUntil(
        lambda: widget.table.rowCount() == 1,
        timeout=3000
    )

    assert widget.table.item(0, 6).text() == "35.2"

    logger.end_flight()


def test_flight_selection(qtbot, tmp_path):

    logger = FlightLogger(tmp_path / "demo.db")

    first_id = logger.start_flight("First")

    logger.save(TelemetryData(altitude_m=10))

    logger.end_flight()

    logger.start_flight("Second")

    logger.save(TelemetryData(altitude_m=50))

    logger.end_flight()

    widget = FlightLogWidget(log_dir=tmp_path)

    qtbot.addWidget(widget)

    widget.show()

    index = widget.flight_selector.findData(first_id)

    widget.flight_selector.setCurrentIndex(index)

    assert widget.table.rowCount() == 1

    assert widget.table.item(0, 6).text() == "10.0"
