import math
import time

from pymavlink import mavutil
from PySide6.QtCore import QThread, Signal

from gcs.core.models import TelemetryData


class TelemetryReader(QThread):

    telemetry_updated = Signal(object)
    error_occurred = Signal(str)

    FIELDS = (
        "latitude",
        "longitude",
        "altitude_m",
        "ground_speed_mps",
        "battery_percent",
        "roll_deg",
        "pitch_deg",
        "yaw_deg"
    )

    def __init__(
        self,
        connection_string="udpin:127.0.0.1:14550",
        baud=57600,
        parent=None
    ):
        super().__init__(parent)

        self.connection_string = connection_string
        self.baud = baud

    def run(self):

        connection = None
        target = None

        last_heartbeat = None
        last_emit = 0.0

        values = {}
        error_message = None

        try:
            connection = mavutil.mavlink_connection(
                self.connection_string,
                baud=self.baud
            )

            while not self.isInterruptionRequested():

                message = connection.recv_match(
                    blocking=True,
                    timeout=0.2
                )

                now = time.monotonic()

                if message is not None:

                    kind = message.get_type()

                    if kind != "BAD_DATA":

                        source = (
                            message.get_srcSystem(),
                            message.get_srcComponent()
                        )

                        if kind == "HEARTBEAT":

                            if (
                                message.autopilot
                                != mavutil.mavlink.MAV_AUTOPILOT_INVALID
                            ):

                                if target is None:
                                    target = source

                                if source == target:
                                    last_heartbeat = now

                        elif (
                            source == target
                            and last_heartbeat is not None
                            and now - last_heartbeat <= 5.0
                        ):

                            decoded = self.decode_message(
                                message
                            )

                            for field, value in decoded.items():
                                values[field] = (value, now)

                connected = (
                    last_heartbeat is not None
                    and now - last_heartbeat <= 5.0
                )

                if not connected:
                    values.clear()

                if now - last_emit >= 0.2:

                    data = self.create_snapshot(
                        connected, values, now
                    )

                    self.telemetry_updated.emit(data)

                    last_emit = now

        except Exception as error:
            error_message = str(error)

        finally:

            if connection is not None:
                connection.close()

            self.telemetry_updated.emit(
                self.create_snapshot(
                    False, {}, time.monotonic()
                )
            )

            if error_message is not None:
                self.error_occurred.emit(error_message)

    def decode_message(self, message):

        kind = message.get_type()

        if kind == "GLOBAL_POSITION_INT":

            return {
                "latitude": message.lat / 1e7,
                "longitude": message.lon / 1e7
            }

        if kind == "VFR_HUD":

            return {
                "altitude_m": message.alt,
                "ground_speed_mps": message.groundspeed
            }

        if kind == "ATTITUDE":

            return {
                "roll_deg": math.degrees(message.roll),
                "pitch_deg": math.degrees(message.pitch),
                "yaw_deg": math.degrees(message.yaw)
            }

        if kind == "SYS_STATUS":

            battery = message.battery_remaining

            return {
                "battery_percent":
                    float(battery)
                    if 0 <= battery <= 100
                    else None
            }

        return {}

    def create_snapshot(self, connected, values, now):

        fields = {}

        for field in self.FIELDS:

            fields[field] = None

            if connected and field in values:

                value, timestamp = values[field]

                if now - timestamp <= 5.0:
                    fields[field] = value

        return TelemetryData(
            connected=connected,
            timestamp=time.time(),
            **fields
        )

    def stop(self):

        self.requestInterruption()
        self.wait()
