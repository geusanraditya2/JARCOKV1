from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QCheckBox, QComboBox, QPushButton


class SettingsPanel(QWidget):
    def __init__(self, open_camera, list_devices, local_available):
        super().__init__()
        self.list_devices = list_devices
        layout = QVBoxLayout(self)
        title = QLabel('Settings')
        title.setObjectName('title')
        layout.addWidget(title)
        self.speech = QCheckBox('Speak assistant responses')
        self.speech.setChecked(True)
        layout.addWidget(self.speech)
        layout.addWidget(QLabel('Speech recognition engine'))
        self.engine = QComboBox()
        self.engine.addItem('Local Whisper (offline)', 'local')
        self.engine.addItem('Google (online, sends audio)', 'google')
        self.engine.setCurrentIndex(0 if local_available else 1)
        layout.addWidget(self.engine)
        layout.addWidget(QLabel('Speech recognition language'))
        self.language = QComboBox()
        self.language.addItem('Bahasa Indonesia', 'id-ID')
        self.language.addItem('English', 'en-US')
        layout.addWidget(self.language)
        layout.addWidget(QLabel('Microphone input'))
        self.device = QComboBox()
        self.device.addItem('Windows default', None)
        layout.addWidget(self.device)
        refresh = QPushButton('List microphones')
        refresh.clicked.connect(self.refresh_devices)
        layout.addWidget(refresh)
        self.device_status = QLabel('Press List microphones to choose an input.')
        self.device_status.setWordWrap(True)
        layout.addWidget(self.device_status)
        layout.addWidget(QLabel('Voice input starts only when you press Microphone.'))
        layout.addWidget(QLabel('AI configuration is loaded from the project .env file at startup.'))
        layout.addWidget(QLabel('Local mode processes audio on this computer.'))
        camera = QPushButton('Enable gesture camera')
        camera.clicked.connect(open_camera)
        layout.addWidget(camera)
        layout.addStretch()

    def refresh_devices(self):
        try:
            devices = self.list_devices()
            self.device.clear()
            self.device.addItem('Windows default', None)
            for index, name in devices:
                self.device.addItem(f'{name} (#{index})', index)
            self.device_status.setText(f'{len(devices)} input devices found.')
        except Exception as exc:
            self.device_status.setText(f'Could not list microphones: {exc}')
