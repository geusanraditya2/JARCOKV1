from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from ui.brand_mark import BrandMark


class Sidebar(QFrame):
    def __init__(self, navigate):
        super().__init__()
        self.setObjectName('sidebar')
        self.setFixedWidth(205)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 22, 14, 18)
        brand_row = QHBoxLayout()
        brand_row.addWidget(BrandMark())
        brand = QLabel('JARCOK')
        brand.setObjectName('brand')
        brand_row.addWidget(brand)
        brand_row.addStretch()
        layout.addLayout(brand_row)
        caption = QLabel('CONTROL WORKSPACE')
        caption.setObjectName('muted')
        layout.addWidget(caption)
        layout.addSpacing(30)
        self.buttons = []
        for index, name in enumerate(['Overview', 'Command Center', 'System Monitor', 'Quick Actions', 'Activity History', 'Settings']):
            button = QPushButton(name)
            button.setObjectName('nav')
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: navigate(i))
            layout.addWidget(button)
            self.buttons.append(button)
        layout.addStretch()
        footer = QLabel('●  LOCAL WORKSPACE')
        footer.setObjectName('muted')
        layout.addWidget(footer)
        self.select(0)

    def select(self, index):
        for i, button in enumerate(self.buttons):
            button.setChecked(i == index)


