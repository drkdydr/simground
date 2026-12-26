
import math

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout
)

import pyqtgraph as pg

from gcs.flight_logger.analysis import prepare_series


class FlightCharts(QWidget):

    def __init__(self):

        super().__init__()

        self.last_update = None

        layout = QVBoxLayout(self)

        self.info = QLabel()
        layout.addWidget(self.info)

        # Summary indicators

        self.summary = QWidget()

        summary_layout = QHBoxLayout(self.summary)

        self.max_altitude = QLabel("--")
        self.max_speed = QLabel("--")
        self.last_battery = QLabel("--")

        summary_layout.addWidget(self.max_altitude)
        summary_layout.addWidget(self.max_speed)
        summary_layout.addWidget(self.last_battery)

        layout.addWidget(self.summary)

        # Graph container

        self.plot_area = QWidget()

        plots_layout = QVBoxLayout(self.plot_area)

        self.curves = {}

        configurations = [
            ("altitude_m", "Altitude", "m", "#E64A47"),
            ("ground_speed_mps", "Ground Speed", "m/s", "#FCFCFC"),
            ("battery_percent", "Battery", "%", "#E64A47")
        ]

        for key, title, unit, color in configurations:

            plot = pg.PlotWidget(
                background="#121212"
            )

            plot.setMinimumHeight(110)

            plot_item = plot.getPlotItem()

            plot_item.setTitle(
                title,
                color="#FCFCFC"
            )

            plot_item.setLabel(
                "bottom", "Time (s)"
            )

            plot_item.setLabel(
                "left", unit
            )

            plot_item.showGrid(
                x=True, y=True, alpha=0.25
            )

            for side in ("left", "bottom"):

                axis = plot_item.getAxis(side)

                axis.setPen("#393939")
                axis.setTextPen("#B3B3B3")

            curve = plot_item.plot(
                [],
                [],
                pen=pg.mkPen(color, width=2),
                symbol="o",
                symbolSize=4,
                symbolBrush=color,
                symbolPen=None,
                connect="finite"
            )

            if key == "battery_percent":
                plot.setYRange(0, 100, padding=0)

            self.curves[key] = curve

            plots_layout.addWidget(plot)

        layout.addWidget(self.plot_area)

        self.update_flight(None, [])

    def update_flight(self, flight, records):

        if flight is None:

            self.last_update = None

            self.info.setText(
                "Select a flight to display its charts."
            )

            self.summary.hide()
            self.plot_area.hide()

            for curve in self.curves.values():
                curve.setData([], [])

            return

        update_key = (
            flight["id"],
            flight["started_at"],
            records
        )

        if update_key == self.last_update:
            return

        self.info.setText(
            f"Flight #{flight['id']} | {flight['name']}"
        )

        times, series = prepare_series(
            records,
            flight["started_at"]
        )

        for key, curve in self.curves.items():

            curve.setData(
                times,
                series[key],
                connect="finite"
            )

        altitude = self.valid_values(
            series["altitude_m"]
        )

        speed = self.valid_values(
            series["ground_speed_mps"]
        )

        battery = self.valid_values(
            series["battery_percent"]
        )

        self.max_altitude.setText(
            f"Max Altitude: {max(altitude):.1f} m"
            if altitude else "Max Altitude: --"
        )

        self.max_speed.setText(
            f"Max Speed: {max(speed):.1f} m/s"
            if speed else "Max Speed: --"
        )

        self.last_battery.setText(
            f"Last Battery: {battery[-1]:.1f}%"
            if battery else "Last Battery: --"
        )

        self.summary.show()
        self.plot_area.show()

        self.last_update = update_key

    def valid_values(self, values):

        return [
            value for value in values
            if math.isfinite(value)
        ]
