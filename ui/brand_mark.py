from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget


class BrandMark(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(28, 30)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor('#49D6E8'), 1.8))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF([QPointF(14, 2), QPointF(26, 9),
            QPointF(26, 21), QPointF(14, 28), QPointF(2, 21), QPointF(2, 9)]))
        painter.setPen(QPen(QColor('#7299FF'), 1.8))
        painter.drawPolygon(QPolygonF([QPointF(14, 8), QPointF(20, 15),
            QPointF(14, 22), QPointF(8, 15)]))

