from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton, QMessageBox


class HistoryPanel(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        title = QLabel('Activity History')
        title.setObjectName('title')
        layout.addWidget(title)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Search activity…')
        self.search.textChanged.connect(self.refresh)
        layout.addWidget(self.search)
        self.list = QListWidget()
        layout.addWidget(self.list)
        row = QHBoxLayout()
        delete = QPushButton('Delete selected')
        delete.clicked.connect(self.delete)
        clear = QPushButton('Clear history')
        clear.clicked.connect(self.clear)
        row.addWidget(delete)
        row.addWidget(clear)
        row.addStretch()
        layout.addLayout(row)
        self.ids = []
        self.refresh()

    def refresh(self, *_):
        rows = self.db.history(self.search.text())
        self.ids = [r['id'] for r in rows]
        self.list.clear()
        for r in rows:
            self.list.addItem(f"{r['created']}  ·  {r['kind']}  ·  {r['content']}")

    def delete(self):
        index = self.list.currentRow()
        if index >= 0 and QMessageBox.question(self, 'Delete activity', 'Delete this activity?') == QMessageBox.StandardButton.Yes:
            self.db.delete_history(self.ids[index])
            self.refresh()

    def clear(self):
        if QMessageBox.question(self, 'Clear history', 'Permanently clear all activity history?') == QMessageBox.StandardButton.Yes:
            self.db.delete_history()
            self.refresh()

