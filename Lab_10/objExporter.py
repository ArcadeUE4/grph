from surfaceAlgorithms import SurfaceAlgorithms


class ObjExporter:
    """Модуль экспорта поверхностей Безье и Ду-Сабина в .obj."""

    @staticmethod
    def exportBezierSurfaceToObj(filePath, controlGrid, subdivisionsCount):
        """Генерирует сетку поверхности Безье и сохраняет её в .obj файл."""
        surfaceGrid = SurfaceAlgorithms.computeBezierSurface(controlGrid, subdivisionsCount)
        if not surfaceGrid:
            return False

        rowsCount = len(surfaceGrid)
        colsCount = len(surfaceGrid[0])

        lines = [
            "# 3D-модель для Поверхности Безье",
        ]

        # Запись всех вершин 
        for r in range(rowsCount):
            for c in range(colsCount):
                pt = surfaceGrid[r][c]
                lines.append(f"v {pt.x:.4f} {pt.y:.4f} {pt.z:.4f}")

        lines.append("")
        lines.append("# Polygonal faces")

        # Запись четырехугольных граней 
        for r in range(rowsCount - 1):
            for c in range(colsCount - 1):
                v1 = r * colsCount + c + 1
                v2 = r * colsCount + (c + 1) + 1
                v3 = (r + 1) * colsCount + (c + 1) + 1
                v4 = (r + 1) * colsCount + c + 1
                lines.append(f"f {v1} {v2} {v3} {v4}")

        with open(filePath, "w", encoding="utf-8") as objFile:
            objFile.write("\n".join(lines) + "\n")

        return True

    @staticmethod
    def exportDooSabinSurfaceToObj(filePath, controlGrid, iterationsCount):
        """Выполняет уточнение Ду-Сабина и сохраняет полигональную сетку в .obj."""
        vertices, faces = SurfaceAlgorithms.computeDooSabinSurface(controlGrid, iterationsCount)
        if not vertices or not faces:
            return False

        lines = [
            "# 3D-модель для Поверхности Ду-Сабина",
        ]

        # Запись всех вершин
        for pt in vertices:
            lines.append(f"v {pt.x:.4f} {pt.y:.4f} {pt.z:.4f}")

        lines.append("")
        lines.append("# Polygonal faces")

        # Запись граней 
        for face in faces:
            indicesStr = " ".join(str(idx + 1) for idx in face)
            lines.append(f"f {indicesStr}")

        with open(filePath, "w", encoding="utf-8") as objFile:
            objFile.write("\n".join(lines) + "\n")

        return True