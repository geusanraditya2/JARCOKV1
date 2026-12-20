import math
from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import QColor, QPainter, QPen, QRadialGradient, QFont
from PySide6.QtWidgets import QWidget


class Orb(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(240, 220)
        self.state = 'IDLE'
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(40)

    def tick(self):
        self.angle = (self.angle + (3 if self.state == 'PROCESSING' else 0.7)) % 360
        self.update()

    def set_state(self, state):
        self.state = state
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = self.rect().center()
        x, y = center.x(), center.y() - 8
        r = min(self.width(), self.height()) * 0.36
        if self.state == "LISTENING":
            r *= 1 + 0.035 * math.sin(self.angle * 0.5)
        color = QColor('#FF647C' if self.state == 'ERROR' else '#49D6E8')
        glow = QRadialGradient(x, y, r * 1.35)
        glow.setColorAt(0, QColor(24, 71, 91, 160))
        glow.setColorAt(0.72, QColor(30, 112, 135, 65))
        glow.setColorAt(1, QColor(8, 13, 22, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(glow)
        p.drawEllipse(QRectF(x-r*1.35, y-r*1.35, r*2.7, r*2.7))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for scale in (0.57, 0.79, 1.0):
            p.setPen(QPen(QColor(50, 105, 128, 150), 1))
            p.drawEllipse(QRectF(x-r*scale, y-r*scale, 2*r*scale, 2*r*scale))
        for i in range(72):
            a = math.radians(i * 5 + self.angle)
            outer = r * 1.08
            inner = outer - (8 if i % 3 == 0 else 3)
            p.setPen(QPen(color if i % 9 == 0 else QColor('#31546A'), 1.5))
            p.drawLine(int(x+inner*math.cos(a)), int(y+inner*math.sin(a)), int(x+outer*math.cos(a)), int(y+outer*math.sin(a)))
        p.setPen(QPen(color, 2))
        rect = QRectF(x-r*.79, y-r*.79, r*1.58, r*1.58)
        for a in (0, 120, 240):
            p.drawArc(rect, int((a+self.angle)*16), 48*16)
        if self.state == 'SPEAKING':
            for i in range(-4, 5):
                h = 5 + abs(math.sin(self.angle*.2+i))*18
                p.drawLine(int(x+i*6), int(y-h), int(x+i*6), int(y+h))
        else:
            font = QFont("Segoe UI", max(12, int(r * 0.16)), QFont.Weight.DemiBold)
            p.setFont(font)
            p.drawText(QRectF(x-r*.55, y-18, r*1.1, 30), Qt.AlignmentFlag.AlignCenter, "JARCOK")
            p.setFont(QFont("Segoe UI", 8))
            p.setPen(QColor("#8494A7"))
            p.drawText(QRectF(x-r*.55, y+12, r*1.1, 18), Qt.AlignmentFlag.AlignCenter, "SYSTEM CORE")
        p.setPen(color)
        p.drawText(QRectF(0, y+r*1.18, self.width(), 20), Qt.AlignmentFlag.AlignCenter, self.state)



