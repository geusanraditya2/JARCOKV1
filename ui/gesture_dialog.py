import threading
from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from core.vision_engine import start_capture


class CaptureThread(QThread):
    frame = Signal(QImage)
    gesture = Signal(str)
    error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.stop = threading.Event()

    def run(self):
        def send_frame(rgb):
            h, w, _ = rgb.shape
            image = QImage(rgb.data, w, h, rgb.strides[0], QImage.Format.Format_RGB888).copy()
            self.frame.emit(image)
        try:
            start_capture(self.stop, send_frame, self.gesture.emit)
        except Exception as exc:
            self.error.emit(str(exc))


class GestureDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Gesture camera')
        self.resize(650, 530)
        self.active = False
        self.pending = False
        self.closing = False
        layout = QVBoxLayout(self)
        self.preview = QLabel('Starting camera…')
        self.preview.setMinimumSize(480, 300)
        from PySide6.QtCore import Qt
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.preview, 1)
        self.status = QLabel('Show an open palm to activate gesture mode.')
        layout.addWidget(self.status)
        confirm = QPushButton('Request gesture confirmation')
        confirm.clicked.connect(self.request_confirmation)
        layout.addWidget(confirm)
        close = QPushButton('Disable camera')
        close.clicked.connect(self.reject)
        layout.addWidget(close)
        self.worker = CaptureThread(self)
        self.worker.frame.connect(self.show_frame)
        self.worker.gesture.connect(self.on_gesture)
        self.worker.error.connect(lambda msg: self.status.setText('Camera unavailable: ' + msg))
        self.worker.finished.connect(self.finished_capture)
        self.worker.start()

    def show_frame(self, image):
        from PySide6.QtCore import Qt
        self.preview.setPixmap(QPixmap.fromImage(image).scaled(
            self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def request_confirmation(self):
        if self.active:
            self.pending = True
            self.status.setText('Show a thumbs up to confirm.')
        else:
            self.status.setText('Show an open palm first.')

    def on_gesture(self, gesture):
        if gesture == 'open palm':
            self.active = True
        elif gesture == 'closed fist':
            self.active = False
            self.pending = False
        elif gesture == 'thumbs up' and self.active and self.pending:
            self.pending = False
            self.status.setText('Gesture confirmation received.')
            return
        if self.pending:
            self.status.setText('Show a thumbs up to confirm.')
        elif gesture != 'thumbs up':
            self.status.setText(f"Gesture mode {'active' if self.active else 'inactive'} · {gesture}")

    def reject(self):
        if self.worker.isRunning():
            self.closing = True
            self.worker.stop.set()
            self.status.setText('Stopping camera…')
        else:
            super().reject()

    def closeEvent(self, event):
        if self.worker.isRunning():
            event.ignore()
            self.reject()
        else:
            event.accept()

    def finished_capture(self):
        if self.closing:
            super().reject()

