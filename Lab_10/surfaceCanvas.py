import math
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPolygonF
from PyQt6.QtWidgets import QWidget

from surfaceAlgorithms import Point3D, SurfaceAlgorithms


class SurfaceCanvas(QWidget):
    """Интерактивный 3D-холст для визуализации поверхностей Безье и Ду-Сабина"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.gridRows = 4
        self.gridCols = 4
        self.controlGrid = []

        
        self.activeSurfaceMode = "Поверхность Безье"  
        self.bezierSubdivisions = 14
        self.dooSabinIterations = 2
        self.dooSabinStage = "Полная сетка"  

        self.showControlMesh = True
        self.showRefinedVertices = True
        self.showSurfaceWireframe = True

        self.yawAngle = -0.55
        self.pitchAngle = 0.45
        self.zoomScale = 1.0

        self.lastMousePos = None
        self.isRotatingCamera = False
        self.selectedNode = None 
        self.projectedNodesCache = {}

        self.setMouseTracking(True)
        self.setMinimumSize(700, 480)
        self.setStyleSheet("background-color: #1E1E1E; border: 1px solid #333333; border-radius: 4px;")

        self.generateDefaultGrid(self.gridRows, self.gridCols)

    def generateDefaultGrid(self, rows, cols):
        """Создает выпуклую волнообразную сетку контрольных вершин заданного размера"""
        self.gridRows = rows
        self.gridCols = cols
        self.controlGrid = []
        spacing = 85.0
        offsetX = (cols - 1) * spacing * 0.5
        offsetY = (rows - 1) * spacing * 0.5

        for r in range(rows):
            rowList = []
            for c in range(cols):
                x = c * spacing - offsetX
                y = r * spacing - offsetY
                # Создаем объемный рельеф
                normR = (r / max(1, rows - 1)) * 2.0 - 1.0
                normC = (c / max(1, cols - 1)) * 2.0 - 1.0
                z = 75.0 * (1.0 - 0.6 * (normR ** 2 + normC ** 2)) + 25.0 * math.sin(normR * 2.5)
                rowList.append(Point3D(x, y, z))
            self.controlGrid.append(rowList)
        self.update()

    def clearGrid(self):
        """Сбрасывает сетку в плоское состояние."""
        for r in range(self.gridRows):
            for c in range(self.gridCols):
                self.controlGrid[r][c].z = 0.0
        self.update()

    def projectPoint3D(self, pt3d):
        """Преобразование 3D-координат в 2D-координаты экрана с учетом углов поворота."""
        cosY = math.cos(self.yawAngle)
        sinY = math.sin(self.yawAngle)
        cosP = math.cos(self.pitchAngle)
        sinP = math.sin(self.pitchAngle)

        
        x1 = pt3d.x * cosY - pt3d.y * sinY
        y1 = pt3d.x * sinY + pt3d.y * cosY
        z1 = pt3d.z

        
        y2 = y1 * cosP - z1 * sinP

        screenX = self.width() * 0.5 + x1 * self.zoomScale
        screenY = self.height() * 0.52 + y2 * self.zoomScale
        return QPointF(screenX, screenY)

    
    def mousePressEvent(self, mouseEvent):
        """Обработка нажатия кнопок мыши для вращения камеры 
        или выбора вершины контрольного полигона."""
        pos = mouseEvent.position()
        self.lastMousePos = pos

        if mouseEvent.button() == Qt.MouseButton.LeftButton:
            for (r, c), screenPt in self.projectedNodesCache.items():
                if math.hypot(screenPt.x() - pos.x(), screenPt.y() - pos.y()) <= 9:
                    self.selectedNode = (r, c)
                    return

        elif mouseEvent.button() == Qt.MouseButton.RightButton:
            self.isRotatingCamera = True

    def mouseMoveEvent(self, mouseEvent):
        pos = mouseEvent.position()
        if self.lastMousePos is None:
            self.lastMousePos = pos
            return

        dx = pos.x() - self.lastMousePos.x()
        dy = pos.y() - self.lastMousePos.y()

        if self.selectedNode is not None and (mouseEvent.buttons() & Qt.MouseButton.LeftButton):
            r, c = self.selectedNode
            self.controlGrid[r][c].z -= dy / max(0.3, self.zoomScale)
            self.controlGrid[r][c].x += (dx * 0.5) / max(0.3, self.zoomScale)
            self.update()

        elif self.isRotatingCamera and (mouseEvent.buttons() & Qt.MouseButton.RightButton):
            self.yawAngle += dx * 0.008
            self.pitchAngle = max(-1.45, min(1.45, self.pitchAngle + dy * 0.008))
            self.update()

        self.lastMousePos = pos

    def mouseReleaseEvent(self, mouseEvent):
        self.isRotatingCamera = False
        self.selectedNode = None

    def wheelEvent(self, wheelEvent):
        delta = wheelEvent.angleDelta().y()
        factor = 1.1 if delta > 0 else 0.9
        self.zoomScale = max(0.3, min(3.0, self.zoomScale * factor))
        self.update()
        
    def paintEvent(self, paintEvent):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if not self.controlGrid:
            return

        # Отрисовка поверхности Безье
        if self.activeSurfaceMode == "Поверхность Безье":
            surfaceGrid = SurfaceAlgorithms.computeBezierSurface(
                self.controlGrid,
                self.bezierSubdivisions
            )
            if surfaceGrid:
                rowsS = len(surfaceGrid)
                colsS = len(surfaceGrid[0])

                # Полупрозрачная заливка полигонов поверхности
                painter.setBrush(QBrush(QColor(33, 150, 243, 45)))
                wirePen = QPen(QColor("#42A5F5"), 1.0) if self.showSurfaceWireframe else QPen(Qt.PenStyle.NoPen)
                painter.setPen(wirePen)

                for r in range(rowsS - 1):
                    for c in range(colsS - 1):
                        poly = QPolygonF([
                            self.projectPoint3D(surfaceGrid[r][c]),
                            self.projectPoint3D(surfaceGrid[r][c + 1]),
                            self.projectPoint3D(surfaceGrid[r + 1][c + 1]),
                            self.projectPoint3D(surfaceGrid[r + 1][c])
                        ])
                        painter.drawPolygon(poly)

                # Выделение граничных кривых Безье
                painter.setPen(QPen(QColor("#82B1FF"), 2.0))
                for c in range(colsS - 1):
                    painter.drawLine(self.projectPoint3D(surfaceGrid[0][c]), self.projectPoint3D(surfaceGrid[0][c + 1]))
                    painter.drawLine(self.projectPoint3D(surfaceGrid[-1][c]), self.projectPoint3D(surfaceGrid[-1][c + 1]))
                for r in range(rowsS - 1):
                    painter.drawLine(self.projectPoint3D(surfaceGrid[r][0]), self.projectPoint3D(surfaceGrid[r + 1][0]))
                    painter.drawLine(self.projectPoint3D(surfaceGrid[r][-1]), self.projectPoint3D(surfaceGrid[r + 1][-1]))

                # Вершины уточненной сетки
                if self.showRefinedVertices:
                    painter.setBrush(QBrush(QColor("#90CAF9")))
                    painter.setPen(Qt.PenStyle.NoPen)
                    for r in range(rowsS):
                        for c in range(colsS):
                            painter.drawEllipse(self.projectPoint3D(surfaceGrid[r][c]), 2.0, 2.0)

        # Отрисовка поверхности Ду-Сабина
        elif self.activeSurfaceMode == "Поверхность Ду-Сабина":
            iters = 1 if self.dooSabinStage == "Точки грани (этап 1)" else self.dooSabinIterations
            vertices, faces = SurfaceAlgorithms.computeDooSabinSurface(self.controlGrid, iters)

            if self.dooSabinStage == "Полная сетка":
                painter.setBrush(QBrush(QColor(76, 175, 80, 50)))
                wirePen = QPen(QColor("#66BB6A"), 1.2) if self.showSurfaceWireframe else QPen(Qt.PenStyle.NoPen)
                painter.setPen(wirePen)
                for face in faces:
                    poly = QPolygonF([self.projectPoint3D(vertices[vIdx]) for vIdx in face])
                    painter.drawPolygon(poly)

            # Отображение точек грани 
            if self.showRefinedVertices or self.dooSabinStage == "Точки грани":
                painter.setBrush(QBrush(QColor("#FFB74D")))
                painter.setPen(QPen(QColor("#212121"), 0.8))
                radius = 4.0 if self.dooSabinStage == "Точки грани (этап 1)" else 2.5
                for v in vertices:
                    painter.drawEllipse(self.projectPoint3D(v), radius, radius)

        # 3. Исходный контрольный полигон
        self.projectedNodesCache.clear()
        if self.showControlMesh:
            dashedPen = QPen(QColor("#888888"), 1.1, Qt.PenStyle.DashLine)
            painter.setPen(dashedPen)
            for r in range(self.gridRows):
                for c in range(self.gridCols):
                    pCurr = self.projectPoint3D(self.controlGrid[r][c])
                    self.projectedNodesCache[(r, c)] = pCurr
                    if c + 1 < self.gridCols:
                        painter.drawLine(pCurr, self.projectPoint3D(self.controlGrid[r][c + 1]))
                    if r + 1 < self.gridRows:
                        painter.drawLine(pCurr, self.projectPoint3D(self.controlGrid[r + 1][c]))

            painter.setFont(QFont("Segoe UI", 8))
            for (r, c), screenPt in self.projectedNodesCache.items():
                painter.setBrush(QBrush(QColor("#E53935")))
                painter.setPen(QPen(QColor("#FFCDD2"), 1.0))
                painter.drawEllipse(screenPt, 4.5, 4.5)

                painter.setPen(QPen(QColor("#BDBDBD")))
                painter.drawText(QPointF(screenPt.x() + 6, screenPt.y() - 5), f"P{r},{c}")