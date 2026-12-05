from dataclasses import dataclass


@dataclass(frozen=True)
class TelemetryData:
    connected: bool = False
    latitude: float | None = None
    longitude: float | None = None
    altitude_m: float | None = None
    ground_speed_mps: float | None = None
    battery_percent: float | None = None
    roll_deg: float | None = None
    pitch_deg: float | None = None
    yaw_deg: float | None = None
    timestamp: float | None = None
