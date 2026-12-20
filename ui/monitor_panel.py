from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QProgressBar
from core.system_monitor import size_text


def muted(text):
    label = QLabel(text)
    label.setObjectName('muted')
    return label


class MonitorPanel(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName('panel')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        title = QLabel('System telemetry')
        title.setObjectName('section')
        layout.addWidget(title)
        layout.addWidget(muted('●  LIVE MONITOR'))
        self.values = {}
        self.bars = {}
        for name in ('CPU', 'RAM', 'Disk', 'Battery'):
            layout.addSpacing(10)
            value = QLabel(name)
            layout.addWidget(value)
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            layout.addWidget(bar)
            self.values[name] = value
            self.bars[name] = bar
        self.extra = muted('Network · waiting')
        layout.addSpacing(12)
        layout.addWidget(self.extra)
        layout.addStretch()

    def update_sample(self, sample):
        for name, key in [('CPU', 'cpu'), ('RAM', 'ram'), ('Disk', 'disk'), ('Battery', 'battery')]:
            value = sample[key]
            self.values[name].setText(f'{name}   {value:.0f}%' if value is not None else f'{name}   N/A')
            self.bars[name].setValue(round(value or 0))
        network = "Connected" if sample["network_up"] else "Disconnected"
        self.extra.setText(f"Available RAM  {size_text(sample['available'])}\n\nNetwork  {network}\n↑ {size_text(sample['upload'])}/s\n↓ {size_text(sample['download'])}/s")



