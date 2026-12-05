from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QTabWidget,
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Ground Control Station")
        self.resize(1280, 720)

        tabs = QTabWidget()

        for title in [
            "Telemetry",
            "Map",
            "Video",
            "Flight Logs",
            "Settings",
        ]:
            page = QWidget()
            layout = QVBoxLayout(page)
            layout.addWidget(QLabel(f"{title} module"))
            tabs.addTab(page, title)

        self.setCentralWidget(tabs)
        self.statusBar().showMessage("Disconnected")
