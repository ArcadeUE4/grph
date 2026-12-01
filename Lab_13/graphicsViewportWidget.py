from typing import List, Optional, Tuple
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF, QFont, QCursor
from PyQt6.QtWidgets import QWidget

from geometryDataBuilder import (
    GeometricVertex,
    SutherlandHodgmanClipper,
    ScanlineFillEngine,
)

class InteractiveGraphicsCanvas(QWidget):
    """Интерактивная графическая область с ручным запуском отсечения."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)

        self.subjectPolygonVertices: List[GeometricVertex] = []
        self.clippingWindowVertices: List[GeometricVertex] = []
        self.clippedResultVertices: List[GeometricVertex] = []
        self.scanlineIntervals: List[Tuple[int, int, int]] = []

        self.activeInputMode = "SubjectPolygon"
        self.staticFillColor = QColor(41, 143, 255, 175)
        self.staticContourColor = QColor(21, 101, 192)

        self.vertexCatchRadius = 12.0
        self.selectedDraggedVertex: Optional[GeometricVertex] = None
        self.hoveredVertex: Optional[GeometricVertex] = None

    def findNearestVertex(
        self, clickX: float, clickY: float
    ) -> Tuple[Optional[GeometricVertex], Optional[str], int]:
        """Находит ближайшую вершину к точке клика и возвращает имя списка и индекс."""
        targetLists = (
            [("SubjectPolygon", self.subjectPolygonVertices), ("ClippingWindow", self.clippingWindowVertices)]
            if self.activeInputMode == "SubjectPolygon"
            else [("ClippingWindow", self.clippingWindowVertices), ("SubjectPolygon", self.subjectPolygonVertices)]
        )

        for listName, vertexList in targetLists:
            for index, vertex in enumerate(vertexList):
                if vertex.distanceFromPoint(clickX, clickY) <= self.vertexCatchRadius:
                    return vertex, listName, index

        return None, None, -1

    def clearPreviousResult(self):
        """Сброс рассчитанного результата при изменении геометрии."""
        self.clippedResultVertices.clear()
        self.scanlineIntervals.clear()

    def mousePressEvent(self, event):
        """Обрабатывает нажатие кнопки мыши для добавления, перемещения или удаления вершин."""
        clickPosition = event.position()
        clickX = clickPosition.x()
        clickY = clickPosition.y()

        nearestVertex, listName, vertexIndex = self.findNearestVertex(clickX, clickY)

        if event.button() == Qt.MouseButton.LeftButton:
            if nearestVertex is not None:
                self.selectedDraggedVertex = nearestVertex
            else:
                createdVertex = GeometricVertex(clickX, clickY)
                if self.activeInputMode == "SubjectPolygon":
                    self.subjectPolygonVertices.append(createdVertex)
                else:
                    self.clippingWindowVertices.append(createdVertex)
                self.clearPreviousResult()

        elif event.button() == Qt.MouseButton.RightButton:
            if nearestVertex is not None and listName is not None and vertexIndex != -1:
                targetList = (
                    self.subjectPolygonVertices
                    if listName == "SubjectPolygon"
                    else self.clippingWindowVertices
                )
                targetList.pop(vertexIndex)
                self.clearPreviousResult()

        self.update()
        if self.parent() and hasattr(self.parent(), "refreshInspectorView"):
            self.parent().refreshInspectorView()

    def mouseMoveEvent(self, event):
        """ Обрабатывает перемещение мыши для перетаскивания вершин и изменения курсора при наведении на вершину."""
        cursorPosition = event.position()
        cursorX = cursorPosition.x()
        cursorY = cursorPosition.y()

        if self.selectedDraggedVertex is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.selectedDraggedVertex.coordinateX = cursorX
            self.selectedDraggedVertex.coordinateY = cursorY
            self.clearPreviousResult()
            self.update()
            if self.parent() and hasattr(self.parent(), "refreshInspectorView"):
                self.parent().refreshInspectorView()
            return

        foundVertex, _, _ = self.findNearestVertex(cursorX, cursorY)
        if foundVertex is not None:
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            self.hoveredVertex = foundVertex
        else:
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
            self.hoveredVertex = None

        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.selectedDraggedVertex = None
            self.update()

    def performManualClipping(self):
        """Ручной запуск отсечения и заливки по нажатию кнопки."""
        if len(self.subjectPolygonVertices) >= 3 and len(self.clippingWindowVertices) >= 3:
            self.clippedResultVertices = SutherlandHodgmanClipper.executeClipping(
                self.subjectPolygonVertices, self.clippingWindowVertices
            )
            self.scanlineIntervals = ScanlineFillEngine.calculateScanlineIntervals(
                self.clippedResultVertices
            )
        else:
            self.clippedResultVertices.clear()
            self.scanlineIntervals.clear()
        self.update()

    def resetAllShapes(self):
        self.subjectPolygonVertices.clear()
        self.clippingWindowVertices.clear()
        self.clippedResultVertices.clear()
        self.scanlineIntervals.clear()
        self.selectedDraggedVertex = None
        self.hoveredVertex = None
        self.update()

    def loadExampleShapes(self):
        self.resetAllShapes()
        canvasWidth = self.width() if self.width() > 200 else 700
        canvasHeight = self.height() if self.height() > 200 else 500

        centerX = canvasWidth / 2
        centerY = canvasHeight / 2

        self.subjectPolygonVertices = [
            GeometricVertex(centerX - 240, centerY - 150),
            GeometricVertex(centerX + 160, centerY - 170),
            GeometricVertex(centerX + 260, centerY + 20),
            GeometricVertex(centerX + 180, centerY + 180),
            GeometricVertex(centerX - 20, centerY + 50),
            GeometricVertex(centerX - 160, centerY + 170),
        ]

        self.clippingWindowVertices = [
            GeometricVertex(centerX - 140, centerY - 130),
            GeometricVertex(centerX + 140, centerY - 130),
            GeometricVertex(centerX + 220, centerY + 10),
            GeometricVertex(centerX + 130, centerY + 160),
            GeometricVertex(centerX - 130, centerY + 160),
            GeometricVertex(centerX - 210, centerY + 10),
        ]

        self.performManualClipping()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        width = self.width()
        height = self.height()

        painter.fillRect(0, 0, width, height, QColor(255, 255, 255))

        gridPen = QPen(QColor(240, 243, 246), 1, Qt.PenStyle.SolidLine)
        painter.setPen(gridPen)
        for lineX in range(0, width, 25):
            painter.drawLine(lineX, 0, lineX, height)
        for lineY in range(0, height, 25):
            painter.drawLine(0, lineY, width, lineY)

        # Заливка фигуры статичным синим цветом по результату отсечения
        if self.scanlineIntervals:
            painter.setPen(QPen(self.staticFillColor, 1, Qt.PenStyle.SolidLine))
            for scanlineY, spanStartX, spanEndX in self.scanlineIntervals:
                painter.drawLine(spanStartX, scanlineY, spanEndX, scanlineY)

        if self.clippedResultVertices and len(self.clippedResultVertices) >= 3:
            self.renderPolygonOutline(
                painter,
                self.clippedResultVertices,
                lineColor=self.staticContourColor,
                isClosed=True,
                pointColor=self.staticContourColor,
                isDashed=False,
                lineWidth=2,
            )

        # Исходный многоугольник
        if len(self.subjectPolygonVertices) >= 2:
            self.renderPolygonOutline(
                painter,
                self.subjectPolygonVertices,
                lineColor=QColor(120, 130, 145),
                isClosed=(len(self.subjectPolygonVertices) >= 3),
                pointColor=QColor(90, 100, 115),
                isDashed=True,
                lineWidth=1,
            )

        # Выпуклое окно отсечения
        if len(self.clippingWindowVertices) >= 2:
            self.renderPolygonOutline(
                painter,
                self.clippingWindowVertices,
                lineColor=QColor(46, 125, 50),
                isClosed=(len(self.clippingWindowVertices) >= 3),
                pointColor=QColor(46, 125, 50),
                isDashed=False,
                lineWidth=2,
            )

    def renderPolygonOutline(
        self,
        painter: QPainter,
        vertices: List[GeometricVertex],
        lineColor: QColor,
        isClosed: bool,
        pointColor: QColor,
        isDashed: bool = False,
        lineWidth: int = 1,
    ):
        penStyle = Qt.PenStyle.DashLine if isDashed else Qt.PenStyle.SolidLine
        painter.setPen(QPen(lineColor, lineWidth, penStyle))

        count = len(vertices)
        edgeLimit = count if isClosed else count - 1

        for index in range(edgeLimit):
            start = vertices[index]
            end = vertices[(index + 1) % count]
            painter.drawLine(
                int(start.coordinateX),
                int(start.coordinateY),
                int(end.coordinateX),
                int(end.coordinateY),
            )

        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        painter.setFont(font)
        for vertexIndex, vertex in enumerate(vertices):
            isHovered = vertex is self.hoveredVertex or vertex is self.selectedDraggedVertex
            radius = 6 if isHovered else 4

            painter.setBrush(QBrush(pointColor))
            borderPenColor = QColor(255, 193, 7) if isHovered else QColor(255, 255, 255)
            painter.setPen(QPen(borderPenColor, 2 if isHovered else 1))

            painter.drawEllipse(
                int(vertex.coordinateX) - radius,
                int(vertex.coordinateY) - radius,
                radius * 2,
                radius * 2,
            )

            painter.setPen(QPen(QColor(50, 50, 50)))
            painter.drawText(
                int(vertex.coordinateX) + 8,
                int(vertex.coordinateY) - 4,
                str(vertexIndex + 1),
            )