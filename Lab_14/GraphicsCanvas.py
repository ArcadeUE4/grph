from typing import List, Optional
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen,
    QBrush, QFont, QPalette,
    QWheelEvent, QPaintEvent,
)
from PyQt6.QtWidgets import QWidget
from GeometryModels import PolygonFace, WarnockRegion


class GraphicsCanvas(QWidget):
    """Графический холст со светлым фоном, координатными осями и масштабной сеткой."""

    def __init__(self, parentWidget: Optional[QWidget] = None):
        super().__init__(parentWidget)
        self.SceneScale: float = 1.0
        self.PanOffset: QPointF = QPointF(0, 0)

        self.ScenePolygons: List[PolygonFace] = []
        self.SubdividedRegions: List[WarnockRegion] = []
        self.ActiveWarnockWindow: QRectF = QRectF(-220, -220, 440, 440)
        self.ShowSubdivisionGrid: bool = True

        self.setMouseTracking(True)
        self.setAutoFillBackground(True)

        lightPalette = self.palette()
        lightPalette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        self.setPalette(lightPalette)

    def SetPolygons(self, polygonsList: List[PolygonFace]) -> None:
        self.ScenePolygons = polygonsList
        self.update()

    def SetSubdividedRegions(self, regionsList: List[WarnockRegion]) -> None:
        self.SubdividedRegions = regionsList
        self.update()

    def SetOutputWindowDimensions(self, windowWidth: float, windowHeight: float) -> None:
        self.ActiveWarnockWindow = QRectF(
            -windowWidth / 2.0, -windowHeight / 2.0, windowWidth, windowHeight
        )
        self.update()

    def SetScaleFactor(self, newScale: float) -> None:
        self.SceneScale = max(0.2, min(newScale, 5.0))
        self.update()

    def wheelEvent(self, wheelEvent: QWheelEvent) -> None:
        deltaSteps = wheelEvent.angleDelta().y() / 120.0
        scaleMultiplier = 1.1 if deltaSteps > 0 else 0.9
        self.SetScaleFactor(self.SceneScale * scaleMultiplier)
        wheelEvent.accept()

    def paintEvent(self, paintEvt: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(255, 255, 255))

        canvasCenter = QPointF(self.width() / 2.0, self.height() / 2.0)
        totalCenter = canvasCenter + self.PanOffset

        painter.save()
        painter.translate(totalCenter)
        painter.scale(self.SceneScale, -self.SceneScale)

        self.DrawCoordinateGrid(painter)
        self.DrawCoordinateAxes(painter)
        self.DrawWarnockRegions(painter)
        self.DrawWarnockBoundary(painter)

        painter.restore()

    def DrawCoordinateGrid(self, painter: QPainter) -> None:
        gridSpacing = 40.0
        visibleWidth = self.width() / self.SceneScale
        visibleHeight = self.height() / self.SceneScale

        gridPen = QPen(QColor(228, 231, 238))
        gridPen.setWidthF(1.0 / self.SceneScale)
        painter.setPen(gridPen)

        startX = -((visibleWidth / 2.0) // gridSpacing + 1) * gridSpacing
        endX = ((visibleWidth / 2.0) // gridSpacing + 1) * gridSpacing
        startY = -((visibleHeight / 2.0) // gridSpacing + 1) * gridSpacing
        endY = ((visibleHeight / 2.0) // gridSpacing + 1) * gridSpacing

        currentX = startX
        while currentX <= endX:
            painter.drawLine(QPointF(currentX, startY), QPointF(currentX, endY))
            currentX += gridSpacing

        currentY = startY
        while currentY <= endY:
            painter.drawLine(QPointF(startX, currentY), QPointF(endX, currentY))
            currentY += gridSpacing

    def DrawCoordinateAxes(self, painter: QPainter) -> None:
        axisPen = QPen(QColor(145, 152, 165), 1.5 / self.SceneScale)
        painter.setPen(axisPen)

        visibleWidth = self.width() / self.SceneScale
        visibleHeight = self.height() / self.SceneScale
        extentX = visibleWidth / 2.0
        extentY = visibleHeight / 2.0

        painter.drawLine(QPointF(-extentX, 0), QPointF(extentX, 0))
        painter.drawLine(QPointF(0, -extentY), QPointF(0, extentY))

        arrowSize = 8.0 / self.SceneScale
        painter.drawLine(QPointF(extentX, 0), QPointF(extentX - arrowSize, arrowSize * 0.5))
        painter.drawLine(QPointF(extentX, 0), QPointF(extentX - arrowSize, -arrowSize * 0.5))

        painter.drawLine(QPointF(0, extentY), QPointF(arrowSize * 0.5, extentY - arrowSize))
        painter.drawLine(QPointF(0, extentY), QPointF(-arrowSize * 0.5, extentY - arrowSize))

    def DrawWarnockBoundary(self, painter: QPainter) -> None:
        boundaryPen = QPen(QColor(46, 125, 50), 2.0 / self.SceneScale, Qt.PenStyle.DashLine)
        painter.setPen(boundaryPen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(self.ActiveWarnockWindow)

    def DrawWarnockRegions(self, painter: QPainter) -> None:
        if not self.SubdividedRegions:
            for polygon in self.ScenePolygons:
                polyPen = QPen(polygon.FillColor.darker(120), 1.5 / self.SceneScale)
                painter.setPen(polyPen)
                painter.setBrush(
                    QBrush(QColor(polygon.FillColor.red(), polygon.FillColor.green(), polygon.FillColor.blue(), 110))
                )
                qtPoints = [QPointF(v[0], v[1]) for v in polygon.Vertices]
                painter.drawPolygon(qtPoints)

                font = QFont("Segoe UI", int(max(7, 8 / self.SceneScale)))
                painter.setFont(font)
                for index, vertex in enumerate(polygon.Vertices):
                    painter.save()
                    painter.translate(vertex[0], vertex[1])
                    painter.scale(1.0 / self.SceneScale, -1.0 / self.SceneScale)
                    painter.setPen(QPen(QColor(50, 55, 65)))
                    painter.drawText(QPointF(4, -4), str(index + 1))
                    painter.restore()
            return

        for region in self.SubdividedRegions:
            if region.AssignedColor:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QBrush(region.AssignedColor))
                painter.drawRect(region.Boundary)

            if self.ShowSubdivisionGrid:
                if region.IsFinished:
                    gridSubPen = QPen(QColor(150, 155, 165, 65), 0.5 / self.SceneScale)
                else:
                    gridSubPen = QPen(QColor(59, 130, 246, 180), 1.2 / self.SceneScale)
                painter.setPen(gridSubPen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(region.Boundary)

        unresolvedList = [r for r in self.SubdividedRegions if not r.IsFinished]
        if unresolvedList:
            nextRegion = unresolvedList[0]
            highlightPen = QPen(QColor(220, 38, 38), 2.0 / self.SceneScale)
            painter.setPen(highlightPen)
            painter.setBrush(QBrush(QColor(220, 38, 38, 35)))
            painter.drawRect(nextRegion.Boundary)