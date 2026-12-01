import math
from typing import List, Tuple
from PyQt6.QtCore import QPointF


class GeometricVertex:
    """Вершина многоугольника с вещественными координатами."""

    def __init__(self, coordinateX: float, coordinateY: float):
        self.coordinateX = coordinateX
        self.coordinateY = coordinateY

    def toQPointF(self) -> QPointF:
        return QPointF(self.coordinateX, self.coordinateY)

    def distanceFromPoint(self, targetX: float, targetY: float) -> float:
        deltaX = self.coordinateX - targetX
        deltaY = self.coordinateY - targetY
        return math.hypot(deltaX, deltaY)


class SutherlandHodgmanClipper:
    """Класс, выполняющий отсечение произвольного многоугольника выпуклым окном."""

    @staticmethod
    def isInsideBoundary(
        testedVertex: GeometricVertex,
        edgeStart: GeometricVertex,
        edgeEnd: GeometricVertex,
        isClockwise: bool,
    ) -> bool:
        crossProduct = (edgeEnd.coordinateX - edgeStart.coordinateX) * (
            testedVertex.coordinateY - edgeStart.coordinateY
        ) - (edgeEnd.coordinateY - edgeStart.coordinateY) * (
            testedVertex.coordinateX - edgeStart.coordinateX
        )
        if isClockwise:
            return crossProduct <= 1e-7
        return crossProduct >= -1e-7

    @staticmethod
    def calculateIntersection(
        segmentStart: GeometricVertex,
        segmentEnd: GeometricVertex,
        edgeStart: GeometricVertex,
        edgeEnd: GeometricVertex,
    ) -> GeometricVertex:
        deltaEdgeX = edgeEnd.coordinateX - edgeStart.coordinateX
        deltaEdgeY = edgeEnd.coordinateY - edgeStart.coordinateY
        deltaSegmentX = segmentEnd.coordinateX - segmentStart.coordinateX
        deltaSegmentY = segmentEnd.coordinateY - segmentStart.coordinateY

        denominator = deltaEdgeX * deltaSegmentY - deltaEdgeY * deltaSegmentX
        if abs(denominator) < 1e-9:
            return segmentEnd

        intersectionT = (
            (segmentStart.coordinateX - edgeStart.coordinateX) * deltaSegmentY
            - (segmentStart.coordinateY - edgeStart.coordinateY) * deltaSegmentX
        ) / denominator

        return GeometricVertex(
            edgeStart.coordinateX + intersectionT * deltaEdgeX,
            edgeStart.coordinateY + intersectionT * deltaEdgeY,
        )

    @classmethod
    def executeClipping(
        cls,
        subjectPolygon: List[GeometricVertex],
        clippingWindow: List[GeometricVertex],
    ) -> List[GeometricVertex]:
        if len(subjectPolygon) < 3 or len(clippingWindow) < 3:
            return []

        # Определение ориентации обхода окна отсечения
        windowSize = len(clippingWindow)
        signedAreaAccumulator = 0.0
        for vertexIndex in range(windowSize):
            firstVertex = clippingWindow[vertexIndex]
            secondVertex = clippingWindow[(vertexIndex + 1) % windowSize]
            signedAreaAccumulator += (
                firstVertex.coordinateX * secondVertex.coordinateY
                - secondVertex.coordinateX * firstVertex.coordinateY
            )
        isClockwise = signedAreaAccumulator < 0

        clippedPolygon = list(subjectPolygon)

        for edgeIndex in range(windowSize):
            edgeStart = clippingWindow[edgeIndex]
            edgeEnd = clippingWindow[(edgeIndex + 1) % windowSize]

            inputPolygon = clippedPolygon
            clippedPolygon = []
            if not inputPolygon:
                break

            previousVertex = inputPolygon[-1]
            previousIsInside = cls.isInsideBoundary(
                previousVertex, edgeStart, edgeEnd, isClockwise
            )

            for currentVertex in inputPolygon:
                currentIsInside = cls.isInsideBoundary(
                    currentVertex, edgeStart, edgeEnd, isClockwise
                )
                if currentIsInside:
                    if not previousIsInside:
                        clippedPolygon.append(
                            cls.calculateIntersection(
                                previousVertex,
                                currentVertex,
                                edgeStart,
                                edgeEnd,
                            )
                        )
                    clippedPolygon.append(currentVertex)
                elif previousIsInside:
                    clippedPolygon.append(
                        cls.calculateIntersection(
                            previousVertex,
                            currentVertex,
                            edgeStart,
                            edgeEnd,
                        )
                    )

                previousVertex = currentVertex
                previousIsInside = currentIsInside

        return clippedPolygon


class ScanlineFillEngine:
    """Построчный алгоритм сканирования и сплошной заливки контура."""

    @classmethod
    def calculateScanlineIntervals(
        cls, polygonVertices: List[GeometricVertex]
    ) -> List[Tuple[int, int, int]]:
        """Возвращает список отрезков заливки"""
        if len(polygonVertices) < 3:
            return []

        intervalsList = []
        pointCount = len(polygonVertices)

        minY = int(min(vertex.coordinateY for vertex in polygonVertices))
        maxY = int(max(vertex.coordinateY for vertex in polygonVertices))

        for scanlineY in range(minY, maxY + 1):
            scanlineIntersections = []

            for edgeIndex in range(pointCount):
                vertexA = polygonVertices[edgeIndex]
                vertexB = polygonVertices[(edgeIndex + 1) % pointCount]

                if int(vertexA.coordinateY) == int(vertexB.coordinateY):
                    continue

                lowerVertex = (
                    vertexA if vertexA.coordinateY < vertexB.coordinateY else vertexB
                )
                upperVertex = (
                    vertexB if vertexA.coordinateY < vertexB.coordinateY else vertexA
                )

                if lowerVertex.coordinateY <= scanlineY < upperVertex.coordinateY:
                    inverseSlope = (
                        upperVertex.coordinateX - lowerVertex.coordinateX
                    ) / (upperVertex.coordinateY - lowerVertex.coordinateY)
                    intersectionX = lowerVertex.coordinateX + inverseSlope * (
                        scanlineY - lowerVertex.coordinateY
                    )
                    scanlineIntersections.append(intersectionX)

            scanlineIntersections.sort()

            for intervalIndex in range(0, len(scanlineIntersections) - 1, 2):
                spanStartX = int(scanlineIntersections[intervalIndex])
                spanEndX = int(scanlineIntersections[intervalIndex + 1])
                intervalsList.append((scanlineY, spanStartX, spanEndX))

        return intervalsList