import math
import random
from typing import List
from PyQt6.QtGui import QColor
from GeometryModels import PolygonFace


class SceneGenerator:
    """Фабрика тестовых сцен из 12 многоугольников (вариант 10г)."""

    @staticmethod
    def CreateVariantTwelvePolygons() -> List[PolygonFace]:
        """Основной набор из 12 многоугольников с различными Z-глубинами."""
        colors = [
            QColor(239, 68, 68),   # Красный
            QColor(59, 130, 246),  # Синий
            QColor(34, 197, 94),   # Зеленый
            QColor(245, 158, 11),  # Янтарный
            QColor(168, 85, 247),  # Фиолетовый
            QColor(20, 184, 166),  # Бирюзовый
            QColor(244, 63, 94),   # Розовый
            QColor(234, 179, 8),   # Желтый
            QColor(99, 102, 241),  # Индиго
            QColor(16, 185, 129),  # Изумрудный
            QColor(217, 119, 6),   # Оранжевый
            QColor(107, 114, 128)  # Серый
        ]

        presetCoordinates = [
            [(-170, -110, 10), (-60, -30, 12), (-110, -170, 15)],
            [(-130, -90, 25), (-20, -15, 25), (-40, -120, 25), (-110, -150, 25)],
            [(-70, -70, 30), (80, -60, 30), (60, 80, 30), (-80, 70, 30)],
            [(0, 0, 45), (120, 40, 45), (50, 130, 45)],
            [(-190, 70, 18), (-80, 85, 18), (-90, 180, 18), (-170, 160, 18)],
            [(-35, 105, 22), (40, 200, 22), (85, 115, 22)],
            [(100, 50, 16), (200, 70, 16), (180, 170, 16), (85, 140, 16)],
            [(75, -45, 35), (180, -10, 35), (135, -115, 35)],
            [(35, -135, 28), (155, -95, 28), (135, -200, 28), (25, -180, 28)],
            [(-45, -145, 40), (40, -125, 40), (-10, -220, 40)],
            [(-20, -20, 50), (30, -20, 50), (20, 30, 50), (-30, 20, 50)],
            [(-105, 15, 60), (125, -75, 60), (120, -60, 60), (-110, 30, 60)],
        ]

        polygonsList: List[PolygonFace] = []
        for index, vertices in enumerate(presetCoordinates):
            polygonsList.append(
                PolygonFace(
                    Identifier=index + 1,
                    Vertices=vertices,
                    FillColor=colors[index]
                )
            )
        return polygonsList

    @staticmethod
    def CreateOverlappingRing() -> List[PolygonFace]:
        """12 фигур в виде кругового перекрытия."""
        polygonsList: List[PolygonFace] = []
        numPolys = 12
        for i in range(numPolys):
            angle = i * (2.0 * math.pi / numPolys)
            radius = 110.0
            cx = radius * math.cos(angle)
            cy = radius * math.sin(angle)
            zDepth = 10.0 + i * 4.0
            verts = [
                (cx - 40, cy - 40, zDepth),
                (cx + 40, cy - 30, zDepth),
                (cx + 30, cy + 40, zDepth),
                (cx - 30, cy + 30, zDepth)
            ]
            polyColor = QColor.fromHsv(int(i * (360 / numPolys)), 190, 210)
            polygonsList.append(PolygonFace(Identifier=i + 1, Vertices=verts, FillColor=polyColor))
        return polygonsList

    @staticmethod
    def CreateRandomPolygons() -> List[PolygonFace]:
        """Случайная сцена из 12 многоугольников."""
        polygonsList: List[PolygonFace] = []
        for i in range(12):
            cx = random.uniform(-140, 140)
            cy = random.uniform(-140, 140)
            cz = random.uniform(5, 70)
            w = random.uniform(40, 90)
            h = random.uniform(40, 90)
            verts = [
                (cx - w / 2, cy - h / 2, cz),
                (cx + w / 2, cy - h / 2, cz),
                (cx + w / 3, cy + h / 2, cz),
                (cx - w / 3, cy + h / 2, cz)
            ]
            polyColor = QColor(random.randint(50, 230), random.randint(50, 230), random.randint(50, 230))
            polygonsList.append(PolygonFace(Identifier=i + 1, Vertices=verts, FillColor=polyColor))
        return polygonsList