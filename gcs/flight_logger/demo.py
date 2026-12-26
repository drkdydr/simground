
import time

from gcs.core.models import TelemetryData
from gcs.flight_logger.logger import FlightLogger


def main():

    logger = FlightLogger("logs/demo.db")

    flight_id = logger.start_flight("Demo Flight")

    print(f"Flight {flight_id} started")

    try:

        for i in range(5):

            data = TelemetryData(
                connected=True,
                latitude=39.92,
                longitude=32.85,
                altitude_m=i * 10,
                ground_speed_mps=i * 2,
                battery_percent=100 - i
            )

            logger.save(data)

            print("Saved:", data.altitude_m, "m")

            time.sleep(1)

    finally:

        logger.end_flight()

        print(f"Flight {flight_id} ended")


if __name__ == "__main__":
    main()

