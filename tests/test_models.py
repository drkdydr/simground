from gcs.core.models import TelemetryData


def test_initial_telemetry():
    data = TelemetryData()

    assert data.connected is False
    assert data.latitude is None
    assert data.battery_percent is None
