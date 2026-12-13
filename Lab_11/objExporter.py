from geometryDataBuilder import GeometryDataBuilder


class ObjFileExporter:
    """Класс для сохранения трехмерных моделей в формат obj."""

    @staticmethod
    def exportFigureToObj(figureName, targetFilePath):
        if figureName == "Тетраэдр":
            vertices, _, faces = GeometryDataBuilder.createTetrahedron()
            englishObjectName = "Tetrahedron"
        else:
            vertices, _, faces = GeometryDataBuilder.createOctahedron()
            englishObjectName = "Octahedron"

        fileLines = [
            f"# 3D-модель для {englishObjectName}",
            f"o {englishObjectName}",
            ""
        ]

        # Запись вершин
        for vertex in vertices:
            x, y, z = vertex
            fileLines.append(f"v {x:.6f} {y:.6f} {z:.6f}")

        fileLines.append("")

        # Запись полигональных граней 
        for face in faces:
            indexA, indexB, indexC = face
            fileLines.append(f"f {indexA + 1} {indexB + 1} {indexC + 1}")

        with open(targetFilePath, "w", encoding="utf-8") as objFile:
            objFile.write("\n".join(fileLines) + "\n")