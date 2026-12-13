from typing import List
from GeometryModels import PolygonFace


class ObjExporter:
    """Модуль экспорта 3D в текстовый формат .obj."""

    @staticmethod
    def ExportToObjFile(
        filePath: str,
        polygonsList: List[PolygonFace],
        extrudeToVolume: bool = True,
        extrusionDepth: float = 20.0
    ) -> str:
        """
        Сохраняет список многоугольников в файл формата .obj.
        Возвращает строку со статистикой экспорта.
        """
        lines = [
            "# 3D-модель для Алгоритма Варнока"
        ]

        globalVertexIndex = 1
        totalFacesCount = 0

        for polygon in polygonsList:
            objectName = f"Polygon_{polygon.Identifier}"
            lines.append(f"o {objectName}")

            verticesCount = len(polygon.Vertices)

            if not extrudeToVolume:
                # Плоский многоугольник в 3D-пространстве
                for vx, vy, vz in polygon.Vertices:
                    lines.append(f"v {vx:.4f} {vy:.4f} {vz:.4f}")

                faceIndices = " ".join(
                    str(globalVertexIndex + i) for i in range(verticesCount)
                )
                lines.append(f"f {faceIndices}")

                globalVertexIndex += verticesCount
                totalFacesCount += 1
            else:
                # Объёмная призма
                for vx, vy, vz in polygon.Vertices:
                    lines.append(f"v {vx:.4f} {vy:.4f} {vz:.4f}")

                # Задние вершины
                for vx, vy, vz in polygon.Vertices:
                    lines.append(f"v {vx:.4f} {vy:.4f} {(vz - extrusionDepth):.4f}")

                frontStart = globalVertexIndex
                backStart = globalVertexIndex + verticesCount

                # Передняя грань
                frontFace = " ".join(str(frontStart + i) for i in range(verticesCount))
                lines.append(f"f {frontFace}")

                # Задняя грань
                backFace = " ".join(
                    str(backStart + i) for i in reversed(range(verticesCount))
                )
                lines.append(f"f {backFace}")

                # Боковые грани
                for i in range(verticesCount):
                    nextIdx = (i + 1) % verticesCount
                    v1 = frontStart + i
                    v2 = frontStart + nextIdx
                    v3 = backStart + nextIdx
                    v4 = backStart + i
                    lines.append(f"f {v1} {v2} {v3} {v4}")

                globalVertexIndex += verticesCount * 2
                totalFacesCount += 2 + verticesCount

            lines.append("")

        with open(filePath, "w", encoding="utf-8") as objFile:
            objFile.write("\n".join(lines))

        totalVertices = globalVertexIndex - 1
        return (
            f"Экспорт OBJ завершён: объектов - {len(polygonsList)}, "
            f"вершин - {totalVertices}, граней - {totalFacesCount}."
        )