import math


class Point3D:
    """Трехмерная точка"""

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def copy(self):
        return Point3D(self.x, self.y, self.z)

    def __add__(self, other):
        return Point3D(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Point3D(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar):
        return Point3D(self.x * scalar, self.y * scalar, self.z * scalar)

    def __truediv__(self, scalar):
        return Point3D(self.x / scalar, self.y / scalar, self.z / scalar)


class SurfaceAlgorithms:
    """Алгоритмы построения поверхностей Безье и Ду-Сабина."""

    @staticmethod
    def bernsteinPolynomial(n, i, t):
        """Вычисление полинома Бернштейна."""
        binomialCoeff = math.comb(n, i)
        return binomialCoeff * (t ** i) * ((1.0 - t) ** (n - i))

    @staticmethod
    def computeBezierSurface(controlGrid, stepsCount=14):
        """
        Расчет сетки точек поверхности Безье для массива вершин размера.
        """
        rowsCount = len(controlGrid)
        if rowsCount == 0:
            return []
        colsCount = len(controlGrid[0])
        if colsCount == 0:
            return []

        n = rowsCount - 1
        m = colsCount - 1

        surfaceGrid = []
        for uIdx in range(stepsCount + 1):
            u = uIdx / stepsCount
            rowPoints = []
            for vIdx in range(stepsCount + 1):
                v = vIdx / stepsCount
                accX, accY, accZ = 0.0, 0.0, 0.0
                for i in range(rowsCount):
                    bu = SurfaceAlgorithms.bernsteinPolynomial(n, i, u)
                    for j in range(colsCount):
                        bv = SurfaceAlgorithms.bernsteinPolynomial(m, j, v)
                        weight = bu * bv
                        pt = controlGrid[i][j]
                        accX += pt.x * weight
                        accY += pt.y * weight
                        accZ += pt.z * weight
                rowPoints.append(Point3D(accX, accY, accZ))
            surfaceGrid.append(rowPoints)
        return surfaceGrid

    @staticmethod
    def buildInitialMeshFromGrid(controlGrid):
        """
        Преобразует регулярную сетку точек в структуру полигональной сетки
        для алгоритма Ду-Сабина.
        """
        rowsCount = len(controlGrid)
        colsCount = len(controlGrid[0])
        vertices = []
        for r in range(rowsCount):
            for c in range(colsCount):
                vertices.append(controlGrid[r][c].copy())

        faces = []
        for r in range(rowsCount - 1):
            for c in range(colsCount - 1):
                idx00 = r * colsCount + c
                idx01 = r * colsCount + (c + 1)
                idx11 = (r + 1) * colsCount + (c + 1)
                idx10 = (r + 1) * colsCount + c
                faces.append([idx00, idx01, idx11, idx10])

        return vertices, faces

    @staticmethod
    def computeDooSabinStep(vertices, faces):
        """
        Один шаги уточнения поверхности методом Ду-Сабина
        """
        newVertices = []
        facePointMap = {}          
        vertexToFaceCorners = {}   
        edgeToCorners = {}         

        # Вычисление новых точек грани для каждой вершины каждого полигона
        for faceIdx, face in enumerate(faces):
            k = len(face)
            # Середина (центроид) грани
            faceCenter = Point3D(0.0, 0.0, 0.0)
            for vIdx in face:
                faceCenter += vertices[vIdx]
            faceCenter /= k

            for localIdx in range(k):
                vCurr = face[localIdx]
                vPrev = face[(localIdx - 1) % k]
                vNext = face[(localIdx + 1) % k]

                # Середины двух инцидентных ребер
                edgeMidPrev = (vertices[vCurr] + vertices[vPrev]) * 0.5
                edgeMidNext = (vertices[vCurr] + vertices[vNext]) * 0.5

                # Точка грани
                newPoint = (vertices[vCurr] + edgeMidPrev + edgeMidNext + faceCenter) * 0.25
                newVertIdx = len(newVertices)
                newVertices.append(newPoint)

                facePointMap[(faceIdx, localIdx)] = newVertIdx
                vertexToFaceCorners.setdefault(vCurr, []).append((faceIdx, newVertIdx))

        # Новые грани внутри каждой исходной грани
        newFaces = []
        for faceIdx, face in enumerate(faces):
            k = len(face)
            fFace = [facePointMap[(faceIdx, i)] for i in range(k)]
            newFaces.append(fFace)

            # Регистрация ребер для создания граней
            for i in range(k):
                vA = face[i]
                vB = face[(i + 1) % k]
                newVA = facePointMap[(faceIdx, i)]
                newVB = facePointMap[(faceIdx, (i + 1) % k)]
                edgeKey = (min(vA, vB), max(vA, vB))
                edgeToCorners.setdefault(edgeKey, []).append((vA, vB, newVA, newVB))

        # Новые четырехугольные грани вдоль общих внутренних ребер
        for edgeKey, incidentList in edgeToCorners.items():
            if len(incidentList) == 2:
                _, _, f0A, f0B = incidentList[0]
                _, _, f1A, f1B = incidentList[1]
                # Противоположный обход ребра в смежных гранях
                newFaces.append([f0A, f0B, f1A, f1B])

        # Новые грани вокруг внутренних вершин
        for oldVertIdx, corners in vertexToFaceCorners.items():
            if len(corners) >= 3:
                center = vertices[oldVertIdx]
                sortedCorners = sorted(
                    corners,
                    key=lambda item: math.atan2(
                        newVertices[item[1]].y - center.y,
                        newVertices[item[1]].x - center.x
                    )
                )
                # Добавляем V-грань только если все инцидентные ребра внутренние
                incidentEdgesCount = sum(
                    1 for ek, inc in edgeToCorners.items()
                    if oldVertIdx in ek and len(inc) == 2
                )
                if incidentEdgesCount == len(corners):
                    newFaces.append([item[1] for item in sortedCorners])

        return newVertices, newFaces

    @staticmethod
    def computeDooSabinSurface(controlGrid, iterationsCount=2):
        """Многократное применение уточнения Ду-Сабина к контрольной сетке."""
        vertices, faces = SurfaceAlgorithms.buildInitialMeshFromGrid(controlGrid)
        for _ in range(iterationsCount):
            vertices, faces = SurfaceAlgorithms.computeDooSabinStep(vertices, faces)
        return vertices, faces