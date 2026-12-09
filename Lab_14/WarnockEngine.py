from typing import List, Tuple
from PyQt6.QtCore import QRectF, QPointF
from PyQt6.QtGui import QColor
from GeometryModels import PolygonFace, WarnockRegion


class WarnockEngine:
    """Вычислительное ядро алгоритма разбиения области Варнока."""

    def __init__(self):
        self.ScenePolygons: List[PolygonFace] = []
        self.UnresolvedRegionsQueue: List[WarnockRegion] = []
        self.FinishedDisplayRegions: List[WarnockRegion] = []
        self.MinResolutionLimit: float = 4.0

    def SetPolygons(self, polygonsList: List[PolygonFace]) -> None:
        self.ScenePolygons = polygonsList

    def SetMinResolution(self, minLimit: float) -> None:
        self.MinResolutionLimit = max(1.0, minLimit)

    def Reset(self, initialWindowRect: QRectF) -> str:
        self.UnresolvedRegionsQueue.clear()
        self.FinishedDisplayRegions.clear()
        self.UnresolvedRegionsQueue.append(WarnockRegion(Boundary=initialWindowRect))
        return f"Алгоритм сброшен (многоугольников: {len(self.ScenePolygons)}). Готов к выполнению."

    def GetAllRegionsForRender(self) -> List[WarnockRegion]:
        """Возвращает объединённый список завершённых и ожидающих областей для отрисовки."""
        if not self.FinishedDisplayRegions and len(self.UnresolvedRegionsQueue) == 1:
            return []
        return list(self.FinishedDisplayRegions) + self.UnresolvedRegionsQueue

    def ClassifyPolygonRelative(self, polygon: PolygonFace, regionRect: QRectF) -> str:
        """Классификация взаимного расположения окна и многоугольника."""
        pMinX, pMaxX, pMinY, pMaxY = polygon.GetBoundingBox()
        wLeft = regionRect.left()
        wRight = regionRect.right()
        wBottom = regionRect.top()
        wTop = regionRect.bottom()

        if pMaxX < wLeft or pMinX > wRight or pMaxY < min(wBottom, wTop) or pMinY > max(wBottom, wTop):
            return "Внешний"

        corners = [
            (regionRect.left(), regionRect.top()),
            (regionRect.right(), regionRect.top()),
            (regionRect.right(), regionRect.bottom()),
            (regionRect.left(), regionRect.bottom()),
        ]
        if all(polygon.ContainsPoint(cx, cy) for cx, cy in corners):
            return "Охватывающий"

        if all(regionRect.contains(QPointF(v[0], v[1])) for v in polygon.Vertices):
            return "Внутренний"

        return "Пересекающий"

    def ExecuteSingleStep(self) -> Tuple[bool, Optinal[str]]:
        """
        Выполняет один шаг разбиения квадродерева.
        Возвращает кортеж (успех_шага, текстовое_сообщение_для_лога).
        """
        if not self.UnresolvedRegionsQueue:
            return False, "Разбиение завершено. Очередь пуста."

        currentRegion = self.UnresolvedRegionsQueue.pop(0)
        regionRect = currentRegion.Boundary

        externalPolys: List[PolygonFace] = []
        internalPolys: List[PolygonFace] = []
        surroundingPolys: List[PolygonFace] = []
        intersectingPolys: List[PolygonFace] = []

        for poly in self.ScenePolygons:
            relation = self.ClassifyPolygonRelative(poly, regionRect)
            if relation == "Внешний":
                externalPolys.append(poly)
            elif relation == "Охватывающий":
                surroundingPolys.append(poly)
            elif relation == "Внутренний":
                internalPolys.append(poly)
            else:
                intersectingPolys.append(poly)

        # Случай 1: Все многоугольники внешние -> заливка белым фоном
        if len(externalPolys) == len(self.ScenePolygons):
            currentRegion.AssignedColor = QColor(255, 255, 255)
            currentRegion.IsFinished = True
            self.FinishedDisplayRegions.append(currentRegion)
            return True, None

        # Случай 2: Ближайший охватывающий многоугольник перекрывает все остальные
        if surroundingPolys:
            centerX = regionRect.center().x()
            centerY = regionRect.center().y()
            surroundingPolys.sort(key=lambda p: p.GetZAt(centerX, centerY), reverse=True)
            closestSurrounding = surroundingPolys[0]
            closestZ = closestSurrounding.GetZAt(centerX, centerY)

            allOthersFarther = all(
                otherPoly.GetZAt(centerX, centerY) <= closestZ
                for otherPoly in internalPolys + intersectingPolys
            )

            if allOthersFarther:
                currentRegion.AssignedColor = closestSurrounding.FillColor
                currentRegion.IsFinished = True
                self.FinishedDisplayRegions.append(currentRegion)
                return True, None

        # Случай 3: Достигнут минимальный предел разрешения
        if regionRect.width() <= self.MinResolutionLimit or regionRect.height() <= self.MinResolutionLimit:
            centerX = regionRect.center().x()
            centerY = regionRect.center().y()
            candidatePolys = [
                p for p in (surroundingPolys + internalPolys + intersectingPolys)
                if p.ContainsPoint(centerX, centerY)
            ]
            if candidatePolys:
                candidatePolys.sort(key=lambda p: p.GetZAt(centerX, centerY), reverse=True)
                currentRegion.AssignedColor = candidatePolys[0].FillColor
            else:
                currentRegion.AssignedColor = QColor(255, 255, 255)

            currentRegion.IsFinished = True
            self.FinishedDisplayRegions.append(currentRegion)
            return True, None

        # Случай 4: Сложная область -> деление на 4 подокна
        halfW = regionRect.width() / 2.0
        halfH = regionRect.height() / 2.0
        x0, y0 = regionRect.left(), regionRect.top()

        subWindows = [
            QRectF(x0, y0, halfW, halfH),
            QRectF(x0 + halfW, y0, halfW, halfH),
            QRectF(x0, y0 + halfH, halfW, halfH),
            QRectF(x0 + halfW, y0 + halfH, halfW, halfH),
        ]

        for subRect in subWindows:
            self.UnresolvedRegionsQueue.append(WarnockRegion(Boundary=subRect))

        statusMessage = (
            f"Деление [{int(regionRect.width())}x{int(regionRect.height())}] → 4 части. "
            f"Осталось в очереди: {len(self.UnresolvedRegionsQueue)}"
        )
        return True, statusMessage

    def ExecuteAllSteps(self) -> Tuple[int, List[str]]:
        """Выполняет полное разбиение до исчерпания очереди."""
        stepCount = 0
        logs: List[str] = []
        while self.UnresolvedRegionsQueue:
            executed, msg = self.ExecuteSingleStep()
            if not executed:
                break
            if msg:
                logs.append(msg)
            stepCount += 1
        logs.append(f"Алгоритм завершен за {stepCount} шагов.")
        return stepCount, logs