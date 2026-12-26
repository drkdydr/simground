
from pathlib import Path

from gcs.telemetry.reader import TelemetryReader
from gcs.video.widget import VideoWidget
from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import QPixmap, QIcon, QShortcut, QKeySequence

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QStyle
)

from gcs.core.models import TelemetryData
from gcs.flight_logger.widget import FlightLogWidget


class ExpandablePanel(QFrame):

    expand_requested = Signal(object)

    def __init__(self, title, content):
        super().__init__()

        self.title = title
        self.content = content

        self.setObjectName("panel")

        self.panel_layout = QVBoxLayout(self)

        # Clickable panel header
        self.header = QPushButton(title)
        self.header.setObjectName("panelHeader")

        self.header.setIcon(
            self.style().standardIcon(
                QStyle.StandardPixmap.SP_TitleBarMaxButton
            )
        )

        self.header.setToolTip("Expand to full screen")

        self.header.clicked.connect(self.request_expand)

        self.panel_layout.addWidget(self.header)
        self.panel_layout.addWidget(self.content, 1)

    def request_expand(self):
        self.expand_requested.emit(self)

    def take_content(self):
        self.panel_layout.removeWidget(self.content)
        return self.content

    def restore_content(self):
        self.panel_layout.addWidget(self.content, 1)


class MainWindow(QMainWindow):

    @Slot(str)
    def show_telemetry_error(self, message):

        self.connection_label.setText(
            f"Telemetry error: {message}"
        )

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Ground Control Station")

        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)

        self.active_panel = None
        self.saved_splitter_sizes = []

        # Main container

        root = QWidget()
        root.setObjectName("root")

        self.setCentralWidget(root)

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(8, 8, 8, 8)
        root_layout.setSpacing(6)

        # ==========================
        # APPLICATION HEADER
        # ==========================

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)

        self.logo = QLabel()
        self.logo.setFixedHeight(64)

        self.logo.setAlignment(
                Qt.AlignmentFlag.AlignLeft
                | Qt.AlignmentFlag.AlignVCenter
        )

        logo_path = (
            Path(__file__).resolve().parents[1]
            / "assets"
            / "logo.jpg"
        )

        pixmap = QPixmap(str(logo_path))

        if not pixmap.isNull():

            pixmap = pixmap.scaled(
                96,
                60,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

            self.logo.setPixmap(pixmap)
            self.logo.setFixedWidth(pixmap.width())

            self.setWindowIcon(
                QIcon(str(logo_path))
            )

        else:
            self.logo.setFixedWidth(96)
            self.logo.setText("TEAM LOGO")

        header_layout.addWidget(self.logo)

        self.heading = QLabel(
            "GROUND CONTROL STATION"
        )

        self.heading.setObjectName("appHeading")

        header_layout.addWidget(self.heading)
        header_layout.addStretch()

        # Custom restore button

        self.restore_button = QPushButton("−")

        self.restore_button.setObjectName(
            "restoreButton"
        )

        self.restore_button.setFixedSize(48, 40)

        self.restore_button.setToolTip(
            "Return to dashboard (Esc)"
        )

        self.restore_button.clicked.connect(
            self.restore_panel
        )

        self.restore_button.hide()

        header_layout.addWidget(self.restore_button)

        root_layout.addLayout(header_layout)

        # ==========================
        # STACKED PAGES
        # ==========================

        self.pages = QStackedWidget()

        root_layout.addWidget(self.pages, 1)

        # Normal dashboard page

        self.dashboard = QWidget()

        dashboard_layout = QVBoxLayout(self.dashboard)

        dashboard_layout.setContentsMargins(0, 0, 0, 0)

        self.pages.addWidget(self.dashboard)

        # Fullscreen panel page

        self.expanded_page = QWidget()

        self.expanded_layout = QVBoxLayout(
            self.expanded_page
        )

        self.expanded_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.pages.addWidget(self.expanded_page)

        # ==========================
        # TELEMETRY
        # ==========================

        telemetry_layout = QHBoxLayout()

        self.altitude_label = self.create_indicator(
            "Altitude", telemetry_layout
        )

        self.speed_label = self.create_indicator(
            "Ground Speed", telemetry_layout
        )

        self.battery_label = self.create_indicator(
            "Battery", telemetry_layout
        )

        self.gps_label = self.create_indicator(
            "GPS Position", telemetry_layout
        )

        dashboard_layout.addLayout(telemetry_layout)

        # ==========================
        # MAP
        # ==========================

        self.map_panel = QWidget()

        self.map_layout = QVBoxLayout(self.map_panel)

        map_placeholder = QLabel(
            "Map module not connected"
        )

        map_placeholder.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.map_layout.addWidget(map_placeholder)

        map_container = self.create_panel(
            "Map", self.map_panel
        )

        # ==========================
        # LIVE CAMERA
        # ==========================

        self.video_panel = VideoWidget(port=5600)

        video_container = self.create_panel(
            "Live Camera", self.video_panel
        )

        # ==========================
        # TOP ROW
        # ==========================

        top_splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        top_splitter.addWidget(map_container)
        top_splitter.addWidget(video_container)

        top_splitter.setSizes([850, 550])

        top_splitter.setChildrenCollapsible(False)

        # ==========================
        # FLIGHT LOGGER
        # ==========================

        self.flight_logs = FlightLogWidget()

        self.flight_logs.setTitle("")
        self.flight_logs.setObjectName("flightContent")

        logs_container = self.create_panel(
            "Flight Logs", self.flight_logs
        )

        # ==========================
        # CONNECTION AND SETTINGS
        # ==========================

        connection_panel = QWidget()

        connection_layout = QVBoxLayout(
            connection_panel
        )

        self.connection_label = QLabel(
            "Telemetry: Disconnected"
        )

        self.video_status_label = QLabel(
            "Video: Offline"
        )

        settings_label = QLabel(
            "Connection settings not configured."
        )

        settings_label.setWordWrap(True)

        connection_layout.addWidget(
            self.connection_label
        )

        connection_layout.addWidget(
            self.video_status_label
        )

        connection_layout.addWidget(settings_label)

        connection_layout.addStretch()

        settings_container = self.create_panel(
            "Connection / Settings",
            connection_panel
        )

        # ==========================
        # BOTTOM ROW
        # ==========================

        bottom_splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        bottom_splitter.addWidget(logs_container)

        bottom_splitter.addWidget(settings_container)

        bottom_splitter.setSizes([1100, 300])

        bottom_splitter.setChildrenCollapsible(False)

        # ==========================
        # COMBINE TOP AND BOTTOM
        # ==========================

        vertical_splitter = QSplitter(
            Qt.Orientation.Vertical
        )

        vertical_splitter.addWidget(top_splitter)

        vertical_splitter.addWidget(bottom_splitter)

        vertical_splitter.setSizes([520, 280])

        vertical_splitter.setChildrenCollapsible(False)

        dashboard_layout.addWidget(
            vertical_splitter, 1
        )

        self.splitters = [
            vertical_splitter,
            top_splitter,
            bottom_splitter
        ]

        self.pages.setCurrentWidget(self.dashboard)

        # ==========================
        # KEYBOARD SHORTCUT
        # ==========================

        self.escape_shortcut = QShortcut(
            QKeySequence("Escape"),
            self
        )

        self.escape_shortcut.activated.connect(
            self.restore_panel
        )

        self.statusBar().showMessage("Disconnected")

        self.telemetry_reader = TelemetryReader(
            connection_string="udpin:127.0.0.1:14550",
            parent=self
        )

        self.telemetry_reader.telemetry_updated.connect(
            self.update_telemetry
        )

        self.telemetry_reader.error_occurred.connect(
            self.show_telemetry_error
        )

        self.telemetry_reader.start()

        # ==========================
        # APPEARANCE
        # ==========================


        self.setStyleSheet("""

            QWidget {
                background-color: #000000;
                color: #FCFCFC;
            }

            QMainWindow, QWidget#root {
                background-color: #000000;
            }

            QFrame#panel {
                background-color: #121212;
                border: 1px solid #393939;
                border-radius: 6px;
            }

            QLabel {
                background-color: transparent;
                color: #FCFCFC;
            }

            QLabel#appHeading {
                font-size: 22px;
                font-weight: bold;
                color: #FCFCFC;
            }

            QLabel#metric {
                font-size: 28px;
                font-weight: bold;
                color: #FCFCFC;
            }

            QPushButton#panelHeader {
                background-color: #242424;
                color: #FCFCFC;
                text-align: left;
                font-weight: bold;
                border: none;
                border-left: 3px solid #AF0A08;
                border-radius: 4px;
                padding: 8px;
            }

            QPushButton#panelHeader:hover {
                background-color: #AF0A08;
            }

            QPushButton#restoreButton {
                background-color: #AF0A08;
                color: #FCFCFC;
                font-size: 24px;
                font-weight: bold;
                border-radius: 5px;
            }

            QPushButton#restoreButton:hover {
                background-color: #D11412;
            }

            QGroupBox#flightContent {
                background-color: #121212;
                border: none;
                margin: 0px;
                padding: 0px;
            }

            QTableWidget {
                background-color: #121212;
                alternate-background-color: #1C1C1C;
                color: #FCFCFC;
                gridline-color: #393939;
                selection-background-color: #680605;
                selection-color: #FCFCFC;
                border: 1px solid #393939;
            }

            QHeaderView::section {
                background-color: #680605;
                color: #FCFCFC;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #393939;
            }

            QTableCornerButton::section {
                background-color: #680605;
                border: 1px solid #393939;
            }

            QPushButton, QComboBox {
                background-color: #242424;
                color: #FCFCFC;
                border: 1px solid #393939;
                border-radius: 4px;
                padding: 6px 12px;
            }

            QPushButton:hover, QComboBox:hover {
                border-color: #AF0A08;
            }

            QPushButton:pressed {
                background-color: #680605;
            }

            QComboBox QAbstractItemView {
                background-color: #121212;
                color: #FCFCFC;
                selection-background-color: #AF0A08;
                selection-color: #FCFCFC;
            }

            QSplitter::handle {
                background-color: #393939;
            }

            QSplitter::handle:hover {
                background-color: #AF0A08;
            }

            QScrollBar {
                background-color: #121212;
            }

            QScrollBar::handle {
                background-color: #393939;
                border-radius: 4px;
            }

            QScrollBar::handle:hover {
                background-color: #AF0A08;
            }

            QStatusBar {
                background-color: #000000;
                color: #B3B3B3;
                border-top: 1px solid #AF0A08;
            }

        """)

    # ==========================
    # PANEL CREATION
    # ==========================

    def create_panel(self, title, content):

        panel = ExpandablePanel(title, content)

        panel.expand_requested.connect(
            self.expand_panel
        )

        return panel

    def create_indicator(self, title, parent_layout):

        label = QLabel("--")

        label.setObjectName("metric")

        label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        panel = self.create_panel(title, label)

        parent_layout.addWidget(panel, 1)

        return label

    # ==========================
    # EXPAND PANEL
    # ==========================

    @Slot(object)
    def expand_panel(self, panel):

        if self.active_panel is not None:
            return

        self.active_panel = panel

        self.saved_splitter_sizes = [
            splitter.sizes()
            for splitter in self.splitters
        ]

        content = panel.take_content()

        self.expanded_layout.addWidget(content, 1)

        self.pages.setCurrentWidget(
            self.expanded_page
        )

        content.show()

        self.heading.setText(
            f"GROUND CONTROL STATION — {panel.title}"
        )

        self.restore_button.show()

    # ==========================
    # RESTORE PANEL
    # ==========================

    @Slot()
    def restore_panel(self):

        if self.active_panel is None:
            return

        panel = self.active_panel

        self.expanded_layout.removeWidget(
            panel.content
        )

        panel.restore_content()

        self.pages.setCurrentWidget(self.dashboard)

        panel.content.show()

        self.active_panel = None

        self.heading.setText(
            "GROUND CONTROL STATION"
        )

        self.restore_button.hide()

        for splitter, sizes in zip(
            self.splitters,
            self.saved_splitter_sizes
        ):
            splitter.setSizes(sizes)

    # ==========================
    # TELEMETRY UPDATES
    # ==========================

    @Slot(object)
    def update_telemetry(self, data: TelemetryData):

        if not data.connected:

            self.altitude_label.setText("--")
            self.speed_label.setText("--")
            self.battery_label.setText("--")
            self.gps_label.setText("--")

            self.connection_label.setText(
                "Telemetry: Disconnected"
            )

            self.statusBar().showMessage(
                "Disconnected"
            )

            return

        self.altitude_label.setText(
            self.format_value(data.altitude_m, "m")
        )

        self.speed_label.setText(
            self.format_value(
                data.ground_speed_mps, "m/s"
            )
        )

        self.battery_label.setText(
            self.format_value(
                data.battery_percent, "%"
            )
        )

        if data.latitude is None or data.longitude is None:

            self.gps_label.setText("--")

        else:

            self.gps_label.setText(
                f"{data.latitude:.5f}, "
                f"{data.longitude:.5f}"
            )

        self.connection_label.setText(
            "Telemetry: Connected"
        )

        self.statusBar().showMessage("Connected")

    def format_value(self, value, unit):

        if value is None:
            return "--"

        return f"{value:.1f} {unit}"

