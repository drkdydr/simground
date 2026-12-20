
import math

from gcs.core.models import TelemetryData
from gcs.flight_logger.logger import FlightLogger
from gcs.flight_logger.widget import FlightLogWidget
from gcs.flight_logger.analysis import prepare_series


def test_prepare_series():

    records = [
        {
            "recorded_at": "2026-12-20T12:00:01+00:00",
            "connected": 1,
            "altitude_m": 10,
            "ground_speed_mps": 2,
            "battery_percent": 100
        },
        {
            "recorded_at": "2026-12-20T12:00:03+00:00",
            "connected": 1,
            "altitude_m": None,
            "ground_speed_mps": 4,
            "battery_percent": 99
        }
    ]

    times, series = prepare_series(
        records,
        "2026-12-20T12:00:00+00:00"
    )

    assert times == [1.0, 3.0]

    assert series["altitude_m"][0] == 10

    assert math.isnan(series["altitude_m"][1])

    assert series["battery_percent"] == [100, 99]


def test_read_complete_flight(tmp_path):

    logger = FlightLogger(tmp_path / "test.db")

    flight_id = logger.start_flight("Test Flight")

    for i in range(5):

        logger.save(
            TelemetryData(altitude_m=i * 10)
        )

    logger.end_flight()

    assert len(logger.read_recent(flight_id, limit=2)) == 2

    assert len(logger.read_flight(flight_id)) == 5


def test_flight_charts_ui(qtbot, tmp_path):

    logger = FlightLogger(tmp_path / "demo.db")

    flight_id = logger.start_flight("Chart Test")

    logger.save(
        TelemetryData(
            connected=True,
            altitude_m=10
        )
    )

    logger.save(
        TelemetryData(
            connected=True,
            altitude_m=20
        )
    )

    logger.end_flight()

    widget = FlightLogWidget(log_dir=tmp_path)

    qtbot.addWidget(widget)

    widget.show()

    index = widget.flight_selector.findData(flight_id)

    widget.flight_selector.setCurrentIndex(index)

    widget.chart_toggle.setChecked(True)

    curve = widget.charts.curves["altitude_m"]

    x, y = curve.getData()

    assert list(y) == [10.0, 20.0]
