import time
from threading import Lock

from PySide6.QtCore import QThread, QTimer, Qt, QRect, Signal
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout
)


class VideoWorker(QThread):

    def __init__(self, port=5600, parent=None):
        super().__init__(parent)

        self.port = port
        self.lock = Lock()
        self.latest_frame = None
        self.error = None

    def run(self):
        receiver = None

        try:
            from gcs.video.receiver import VideoReceiver

            receiver = VideoReceiver(port=self.port)
            receiver.start()

            while not self.isInterruptionRequested():
                frame = receiver.read_frame(timeout_ms=200)

                if frame is not None:
                    with self.lock:
                        self.latest_frame = (
                            frame,
                            time.monotonic()
                        )

        except Exception as error:
            self.error = str(error)

        finally:
            if receiver is not None:
                receiver.stop()

    def take_frame(self):
        with self.lock:
            frame = self.latest_frame
            self.latest_frame = None

        return frame


class VideoCanvas(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.image = None
        self.setMinimumHeight(120)

    def set_image(self, image):
        self.image = image
        self.update()

    def clear_image(self):
        self.image = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#000000"))

        if self.image is None:
            painter.setPen(QColor("#FCFCFC"))
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "No video signal"
            )
            return

        size = self.image.size().scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio
        )

        target = QRect(
            (self.width() - size.width()) // 2,
            (self.height() - size.height()) // 2,
            size.width(),
            size.height()
        )

        painter.drawImage(target, self.image)


class VideoWidget(QWidget):

    status_changed = Signal(str)

    def __init__(self, port=5600, parent=None):
        super().__init__(parent)

        self.port = port
        self.worker = None
        self.last_frame_time = 0

        self.canvas = VideoCanvas()

        self.status_label = QLabel("Disconnected")
        self.start_button = QPushButton("Start Video")
        self.stop_button = QPushButton("Stop Video")

        self.stop_button.setEnabled(False)

        controls = QHBoxLayout()
        controls.addWidget(self.status_label)
        controls.addStretch()
        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas, 1)
        layout.addLayout(controls)

        self.timer = QTimer(self)
        self.timer.setInterval(33)

        self.timer.timeout.connect(self.update_frame)

        self.start_button.clicked.connect(self.start_video)
        self.stop_button.clicked.connect(self.stop_video)

        QApplication.instance().aboutToQuit.connect(self.shutdown)

    def start_video(self):
        if self.worker is not None:
            return

        self.worker = VideoWorker(self.port, self)
        self.worker.finished.connect(self.worker_finished)

        self.last_frame_time = time.monotonic()

        self.status_label.setText("Waiting for video...")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        self.worker.start()
        self.timer.start()

    def update_frame(self):
        if self.worker is None:
            return

        result = self.worker.take_frame()

        if result is not None:
            frame, timestamp = result
            self.last_frame_time = timestamp

            if time.monotonic() - timestamp <= 2.0:
                image = QImage(
                    frame.data,
                    frame.width,
                    frame.height,
                    frame.width * 3,
                    QImage.Format.Format_RGB888
                ).copy()

                self.canvas.set_image(image)
                self.status_label.setText("LIVE")

        if time.monotonic() - self.last_frame_time > 2.0:
            self.canvas.clear_image()
            self.status_label.setText("No signal")

    def stop_video(self):
        if self.worker is not None:
            self.worker.requestInterruption()

        self.timer.stop()
        self.canvas.clear_image()

        self.stop_button.setEnabled(False)
        self.status_label.setText("Stopping...")

    def worker_finished(self):
        if self.worker is None:
            return

        self.timer.stop()
        self.canvas.clear_image()

        if self.worker.error is not None:
            self.status_label.setText(
                f"Error: {self.worker.error}"
            )
        else:
            self.status_label.setText("Disconnected")

        self.worker.deleteLater()
        self.worker = None

        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def shutdown(self):
        self.timer.stop()

        if self.worker is not None:
            self.worker.requestInterruption()
            self.worker.wait()

    def closeEvent(self, event):

        self.telemetry_reader.stop()
        self.video_panel.shutdown()

        super().closeEvent(event)
