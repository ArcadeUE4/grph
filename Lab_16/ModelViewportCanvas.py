import math
from typing import List, Optional, Tuple

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget

from MeshModels import MeshModel
from UiStyles import UiStyles


class ModelViewportCanvas(QWidget):
    """Холст для отображения 3D-моделей."""

    def __init__(self, parentWidget=None):
        super().__init__(parentWidget)
        self.activeModel: Optional[MeshModel] = None
        self.isDarkThemeActive: bool = False

        self.rotationAngleX: float = -25.0
        self.rotationAngleY: float = 35.0
        self.zoomFactor: float = 1.0
        self.normalizedBaseScale: float = 1.0
        self.modelCenterOffset: Tuple[float, float, float] = (0.0, 0.0, 0.0)

        self.lastCursorPosition: Optional[QPointF] = None

        self.setMinimumSize(600, 450)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.applyColorTheme(isDark=False)

    def applyColorTheme(self, isDark: bool) -> None:
        self.isDarkThemeActive = isDark
        self.setStyleSheet(UiStyles.getViewportCanvasStylesheet(isDark))
        self.update()

    def setMeshModel(self, meshModel: MeshModel) -> None:
        """Устанавливает новую модель, центрирует её и подбирает оптимальный масштаб."""
        self.activeModel = meshModel
        self.rotationAngleX = -25.0
        self.rotationAngleY = 35.0
        self.zoomFactor = 1.0
        self.recalculateNormalization()
        self.update()

    def recalculateNormalization(self) -> None:
        """Вычисляет геометрический центр модели и базовый масштаб под размеры холста."""
        if not self.activeModel or not self.activeModel.vertices:
            self.modelCenterOffset = (0.0, 0.0, 0.0)
            self.normalizedBaseScale = 1.0
            return

        xCoords = [vertex[0] for vertex in self.activeModel.vertices]
        yCoords = [vertex[1] for vertex in self.activeModel.vertices]
        zCoords = [vertex[2] for vertex in self.activeModel.vertices]

        minX, maxX = min(xCoords), max(xCoords)
        minY, maxY = min(yCoords), max(yCoords)
        minZ, maxZ = min(zCoords), max(zCoords)

        centerX = (minX + maxX) / 2.0
        centerY = (minY + maxY) / 2.0
        centerZ = (minZ + maxZ) / 2.0
        self.modelCenterOffset = (centerX, centerY, centerZ)

        maxModelDimension = max(maxX - minX, maxY - minY, maxZ - minZ, 1e-5)
        minViewportSide = min(self.width(), self.height())
        self.normalizedBaseScale = (minViewportSide * 0.55) / maxModelDimension

    def projectVertexToScreen(self, vertex: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Центрирует, поворачивает и проецирует вершину на экран."""
        centeredX = vertex[0] - self.modelCenterOffset[0]
        centeredY = vertex[1] - self.modelCenterOffset[1]
        centeredZ = vertex[2] - self.modelCenterOffset[2]

        radiansX = math.radians(self.rotationAngleX)
        cosX, sinX = math.cos(radiansX), math.sin(radiansX)
        rotatedY = centeredY * cosX - centeredZ * sinX
        rotatedZ = centeredY * sinX + centeredZ * cosX

        radiansY = math.radians(self.rotationAngleY)
        cosY, sinY = math.cos(radiansY), math.sin(radiansY)
        finalX = centeredX * cosY + rotatedZ * sinY
        finalDepthZ = -centeredX * sinY + rotatedZ * cosY

        totalScale = self.normalizedBaseScale * self.zoomFactor
        screenX = self.width() / 2.0 + finalX * totalScale
        screenY = self.height() / 2.0 - rotatedY * totalScale

        return (screenX, screenY, finalDepthZ)

    def resizeEvent(self, resizeEvent) -> None:
        super().resizeEvent(resizeEvent)
        if self.activeModel:
            self.recalculateNormalization()

    def mousePressEvent(self, mouseEvent) -> None:
        if mouseEvent.button() == Qt.MouseButton.LeftButton:
            self.lastCursorPosition = mouseEvent.position()

    def mouseMoveEvent(self, mouseEvent) -> None:
        if self.lastCursorPosition is not None and (mouseEvent.buttons() & Qt.MouseButton.LeftButton):
            cursorDelta = mouseEvent.position() - self.lastCursorPosition
            self.rotationAngleY += cursorDelta.x() * 0.5
            self.rotationAngleX += cursorDelta.y() * 0.5
            self.lastCursorPosition = mouseEvent.position()
            self.update()

    def mouseReleaseEvent(self, mouseEvent) -> None:
        if mouseEvent.button() == Qt.MouseButton.LeftButton:
            self.lastCursorPosition = None

    def wheelEvent(self, wheelEvent) -> None:
        scrollDelta = wheelEvent.angleDelta().y()
        if scrollDelta > 0:
            self.zoomFactor *= 1.12
        elif scrollDelta < 0:
            self.zoomFactor = max(0.1, self.zoomFactor / 1.12)
        self.update()

    def paintEvent(self, paintEvent) -> None:
        super().paintEvent(paintEvent)
        viewportPainter = QPainter(self)
        viewportPainter.setRenderHint(QPainter.RenderHint.Antialiasing)

        themeColors = UiStyles.getCanvasColors(self.isDarkThemeActive)

        if not self.activeModel or not self.activeModel.vertices:
            viewportPainter.setPen(themeColors["primaryText"])
            placeholderFont = viewportPainter.font()
            placeholderFont.setPointSize(12)
            viewportPainter.setFont(placeholderFont)
            viewportPainter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Холст для отображения моделей",
            )
            return

        projectedVertices: List[Tuple[float, float, float]] = [
            self.projectVertexToScreen(vertex) for vertex in self.activeModel.vertices
        ]

        sortedRenderFaces = []
        for polygonFace in self.activeModel.faces:
            facePoints = [
                projectedVertices[idx]
                for idx in polygonFace.vertexIndices
                if 0 <= idx < len(projectedVertices)
            ]
            if len(facePoints) < 3:
                continue

            averageDepthZ = sum(point[2] for point in facePoints) / len(facePoints)
            screenPolygon = QPolygonF([QPointF(point[0], point[1]) for point in facePoints])
            faceColorRgb = self.activeModel.getFaceColorRgb(polygonFace)
            sortedRenderFaces.append((averageDepthZ, screenPolygon, faceColorRgb))

        sortedRenderFaces.sort(key=lambda faceItem: faceItem[0])

        wireframePen = QPen(themeColors["wireframe"], 1.0)
        viewportPainter.setPen(wireframePen)

        for _, screenPolygon, (redChannel, greenChannel, blueChannel) in sortedRenderFaces:
            viewportPainter.setBrush(QBrush(QColor(redChannel, greenChannel, blueChannel)))
            viewportPainter.drawPolygon(screenPolygon)

        viewportPainter.setPen(themeColors["secondaryText"])
        viewportPainter.drawText(
            12,
            self.height() - 12,
            f"Вершин: {len(self.activeModel.vertices)} | "
            f"Граней: {len(self.activeModel.faces)} | "
            f"Материалов: {len(self.activeModel.materials)}  "
            f"(ЛКМ — вращение, колесо — масштаб)",
        )