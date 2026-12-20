
import sqlite3
from pathlib import Path

from PySide6.QtCore import QTimer, Qt

from PySide6.QtWidgets import (
    QGroupBox,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QLabel,
    QPushButton,
    QComboBox,
    QCheckBox,
    QSplitter
)

from gcs.flight_logger.logger import FlightLogger

from gcs.flight_logger.charts import FlightCharts


class FlightLogWidget(QGroupBox):

    def __init__(self, log_dir="logs", refresh_ms=1000):

        super().__init__("Flight Logs")

        self.log_dir = Path(log_dir)

        self.logger = None

        self.last_records = None
        self.last_flights = None

        layout = QVBoxLayout(self)

        controls = QHBoxLayout()

        self.source = QComboBox()

        self.source.addItem(
            "Demo logs",
            str(self.log_dir / "demo.db")
        )

        self.source.addItem(
            "Flight logs",
            str(self.log_dir / "flight.db")
        )

        self.flight_selector = QComboBox()

        self.flight_selector.addItem(
            "All records", None
        )

        self.refresh_button = QPushButton("Refresh")

        self.chart_toggle = QCheckBox("Charts")

        controls.addWidget(self.source)
        controls.addWidget(self.flight_selector)
        controls.addWidget(self.refresh_button)
        controls.addWidget(self.chart_toggle)
        controls.addStretch()

        layout.addLayout(controls)

        self.table = QTableWidget()

        self.columns = [
            ("ID", "id"),
            ("Flight ID", "flight_id"),
            ("Time (UTC)", "recorded_at"),
            ("Connected", "connected"),
            ("Latitude", "latitude"),
            ("Longitude", "longitude"),
            ("Altitude (m)", "altitude_m"),
            ("Speed (m/s)", "ground_speed_mps"),
            ("Battery (%)", "battery_percent")
        ]

        self.table.setColumnCount(
            len(self.columns)
        )

        self.table.setHorizontalHeaderLabels([
            title for title, key in self.columns
        ])

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.charts = FlightCharts()

        self.content_splitter = QSplitter(
            Qt.Orientation.Vertical
        )

        self.content_splitter.addWidget(self.table)

        self.content_splitter.addWidget(self.charts)

        self.content_splitter.setChildrenCollapsible(False)

        self.charts.hide()

        layout.addWidget(self.content_splitter, 1)

        self.info = QLabel()

        layout.addWidget(self.info)

        # Signals

        self.refresh_button.clicked.connect(
            self.refresh
        )

        self.source.currentIndexChanged.connect(
            self.change_source
        )

        self.flight_selector.currentIndexChanged.connect(
            self.refresh
        )

        self.chart_toggle.toggled.connect(
            self.toggle_charts
        )

        # Automatic refresh

        self.timer = QTimer(self)

        self.timer.timeout.connect(self.refresh)

        self.timer.start(refresh_ms)

        self.refresh()

    def change_source(self):

        self.logger = None

        self.last_records = None
        self.last_flights = None

        self.table.setRowCount(0)
        self.charts.update_flight(None, [])

        self.update_flights([])

        self.refresh()

    def update_flights(self, flights):

        if flights == self.last_flights:
            return

        selected_id = self.flight_selector.currentData()

        previous_state = self.flight_selector.blockSignals(
            True
        )

        self.flight_selector.clear()

        self.flight_selector.addItem(
            "All records", None
        )

        for flight in flights:

            flight_id = flight["id"]

            name = flight["name"]

            status = (
                "Unfinished"
                if flight["ended_at"] is None
                else "Ended"
            )

            self.flight_selector.addItem(
                f"#{flight_id} - {name} ({status})",
                flight_id
            )

        index = self.flight_selector.findData(
            selected_id
        )

        self.flight_selector.setCurrentIndex(
            max(index, 0)
        )

        self.flight_selector.blockSignals(
            previous_state
        )

        self.last_flights = flights


    def refresh(self):

        db_path = Path(self.source.currentData())

        if not db_path.is_file():

            self.logger = None
            self.last_records = None

            self.update_flights([])

            self.table.setRowCount(0)

            self.charts.update_flight(None, [])

            self.info.setText("No flight records found.")

            return

        selected_session = None
        chart_records = []

        try:

            if self.logger is None:
                self.logger = FlightLogger(db_path)

            flights = self.logger.read_flights()

            self.update_flights(flights)

            selected_flight = self.flight_selector.currentData()

            if (
                self.chart_toggle.isChecked()
                and selected_flight is not None
            ):

                for flight in flights:

                    if flight["id"] == selected_flight:

                        selected_session = flight

                        break

                chart_records = self.logger.read_flight(
                    selected_flight
                )

                records = chart_records[-200:]

            else:

                records = self.logger.read_recent(
                    flight_id=selected_flight,
                    limit=200
                )

        except (sqlite3.Error, OSError) as error:

            self.info.setText(f"Database error: {error}")

            return

        if records != self.last_records:

            self.table.setRowCount(len(records))

            for row_index, record in enumerate(records):

                for column_index, (_, key) in enumerate(
                    self.columns
                ):

                    value = record[key]

                    if value is None:
                        value = "-"

                    item = QTableWidgetItem(str(value))

                    self.table.setItem(
                        row_index,
                        column_index,
                        item
                    )

            self.last_records = records

        if self.chart_toggle.isChecked():

            self.charts.update_flight(
                selected_session,
                chart_records
            )

        self.info.setText(
            f"Showing {len(records)} latest records | Auto-refresh ON"
        )
    
    def toggle_charts(self, checked):

        self.charts.setVisible(checked)

        if checked:
            self.content_splitter.setSizes([200, 500])

        self.refresh()

