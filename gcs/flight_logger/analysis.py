
from datetime import datetime
import math


METRICS = (
    "altitude_m",
    "ground_speed_mps",
    "battery_percent"
)


def prepare_series(records, started_at):

    start = datetime.fromisoformat(started_at)

    times = []

    series = {
        key: [] for key in METRICS
    }

    for record in records:

        timestamp = datetime.fromisoformat(
            record["recorded_at"]
        )

        elapsed = (timestamp - start).total_seconds()

        times.append(elapsed)

        for key in METRICS:

            value = record[key]

            if not record["connected"] or value is None:

                value = float("nan")

            else:

                value = float(value)

                if not math.isfinite(value):
                    value = float("nan")

            series[key].append(value)

    return times, series
