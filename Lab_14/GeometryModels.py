from dataclasses import dataclass
from typing import List, Optional, Tuple
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QColor


@dataclass
class PolygonFace:
    """Модель трехмерного многоугольника с вершинами и цветом заливки."""
    Identifier: int
    Vertices: List[Tuple[float, float, float]]
    FillColor: QColor

    def GetZAt(self, screenX: float, screenY: float) -> float:
        """Вычисляет Z-глубину в точке по уравнению плоскости."""
        x0, y0, z0 = self.Vertices[0]
        x1, y1, z1 = self.Vertices[1]
        x2, y2, z2 = self.Vertices[2]

        ux, uy, uz = x1 - x0, y1 - y0, z1 - z0
        vx, vy, vz = x2 - x0, y2 - y0, z2 - z0

        normalA = uy * vz - uz * vy
        normalB = uz * vx - ux * vz
        normalC = ux * vy - uy * vx
        normalD = -(normalA * x0 + normalB * y0 + normalC * z0)

        if abs(normalC) < 1e-7:
            return min(vertex[2] for vertex in self.Vertices)

        return -(normalA * screenX + normalB * screenY + normalD) / normalC

    def GetBoundingBox(self) -> Tuple[float, float, float, float]:
        """Возвращает габаритный прямоугольник."""
        minX = min(v[0] for v in self.Vertices)
        maxX = max(v[0] for v in self.Vertices)
        minY = min(v[1] for v in self.Vertices)
        maxY = max(v[1] for v in self.Vertices)
        return minX, maxX, minY, maxY

    def ContainsPoint(self, pointX: float, pointY: float) -> bool:
        """Проверка попадания точки внутрь 2D-проекции грани (трассировка луча)."""
        inside = False
        numVertices = len(self.Vertices)
        j = numVertices - 1
        for i in range(numVertices):
            xi, yi = self.Vertices[i][0], self.Vertices[i][1]
            xj, yj = self.Vertices[j][0], self.Vertices[j][1]
            if ((yi > pointY) != (yj > pointY)) and (
                pointX < (xj - xi) * (pointY - yi) / (yj - yi + 1e-12) + xi
            ):
                inside = not inside
            j = i
        return inside


@dataclass
class WarnockRegion:
    """Элементарная область разбиения квадродерева Варнока."""
    Boundary: QRectF
    AssignedColor: Optional[QColor] = None
    IsFinished: bool = False