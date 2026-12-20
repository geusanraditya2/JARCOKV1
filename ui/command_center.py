from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit


class CommandCenter(QWidget):
    def __init__(self, submit, listen):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel('Command Center')
        title.setObjectName('title')
        layout.addWidget(title)
        layout.addWidget(QLabel('Local commands and assistant conversations'))
        self.status = QLabel('●  IDLE')
        self.status.setObjectName('muted')
        layout.addWidget(self.status)
        guide = QPushButton('Daftar perintah')
        guide.clicked.connect(lambda: submit('bantuan'))
        layout.addWidget(guide)
        self.transcript = QTextEdit()
        self.transcript.setReadOnly(True)
        layout.addWidget(self.transcript, 1)
        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText('Enter a command or question…')
        self.input.returnPressed.connect(lambda: self.send(submit))
        row.addWidget(self.input, 1)
        send = QPushButton('Send')
        send.setObjectName('primary')
        send.clicked.connect(lambda: self.send(submit))
        row.addWidget(send)
        self.mic = QPushButton('Microphone')
        self.mic.clicked.connect(listen)
        row.addWidget(self.mic)
        layout.addLayout(row)

    def send(self, submit):
        value = self.input.text().strip()
        if value:
            self.input.clear()
            submit(value)

    def append(self, who, text):
        from html import escape
        self.transcript.append(f'<b>{escape(who)}</b><br>{escape(text).replace(chr(10), "<br>")}<br>')


