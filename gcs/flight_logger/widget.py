import sqlite3
from pathlib import Path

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
    QComboBox
)

from gcs.flight_logger.logger import FlightLogger


class FlightLogWidget(QGroupBox):

    def __init__(self):
        super().__init__("Flight Logs")

        layout = QVBoxLayout(self)

        controls = QHBoxLayout()

        self.source = QComboBox()

        self.source.addItem(
            "Demo logs", "logs/demo.db"
        )

        self.source.addItem(
            "Flight logs", "logs/flight.db"
        )

        refresh_button = QPushButton("Refresh")

        controls.addWidget(self.source)
        controls.addWidget(refresh_button)
        controls.addStretch()

        layout.addLayout(controls)

        self.table = QTableWidget()

        self.columns = [
            ("ID", "id"),
            ("Time (UTC)", "recorded_at"),
            ("Connected", "connected"),
            ("Latitude", "latitude"),
            ("Longitude", "longitude"),
            ("Altitude (m)", "altitude_m"),
            ("Speed (m/s)", "ground_speed_mps"),
            ("Battery (%)", "battery_percent")
        ]

        self.table.setColumnCount(len(self.columns))

        headers = [
            title for title, key in self.columns
        ]

        self.table.setHorizontalHeaderLabels(headers)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        layout.addWidget(self.table)

        self.info = QLabel()
        layout.addWidget(self.info)

        refresh_button.clicked.connect(self.refresh)
        self.source.currentIndexChanged.connect(self.refresh)

        self.refresh()

    def refresh(self):

        self.table.setRowCount(0)

        db_path = Path(self.source.currentData())

        if not db_path.is_file():
            self.info.setText("No flight records found.")
            return

        try:
            logger = FlightLogger(db_path)
            records = logger.read_all()

        except (sqlite3.Error, OSError) as error:
            self.info.setText(f"Database error: {error}")
            return

        visible_records = records[-200:]

        self.table.setRowCount(len(visible_records))

        for row_index, record in enumerate(visible_records):

            for column_index, (_, key) in enumerate(self.columns):

                value = record[key]

                if value is None:
                    value = "-"

                item = QTableWidgetItem(str(value))

                self.table.setItem(
                    row_index,
                    column_index,
                    item
                )

        self.info.setText(
            f"Showing {len(visible_records)} "
            f"of {len(records)} records"
        )
