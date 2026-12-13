import os
from typing import Dict, List, Optional
from MeshModels import MaterialDefinition, MeshModel, PolygonFace


class ObjMtlStorage:
    """Парсер файлов OBJ и MTL."""

    @staticmethod
    def parseMaterialLibrary(mtlFilePath: str) -> Dict[str, MaterialDefinition]:
        """Считывает файл .mtl и возвращает словарь материалов."""
        parsedMaterials: Dict[str, MaterialDefinition] = {}
        if not os.path.isfile(mtlFilePath):
            return parsedMaterials

        activeMaterial: Optional[MaterialDefinition] = None

        with open(mtlFilePath, "r", encoding="utf-8", errors="replace") as mtlFile:
            for rawLine in mtlFile:
                cleanedLine = rawLine.strip()
                if not cleanedLine or cleanedLine.startswith("#"):
                    continue

                if "#" in cleanedLine:
                    cleanedLine = cleanedLine.split("#", 1)[0].strip()

                lineTokens = cleanedLine.split()
                if not lineTokens:
                    continue

                directive = lineTokens[0]

                if directive == "newmtl" and len(lineTokens) >= 2:
                    materialName = lineTokens[1]
                    activeMaterial = MaterialDefinition(materialName=materialName)
                    parsedMaterials[materialName] = activeMaterial

                elif activeMaterial is not None:
                    if directive == "Kd" and len(lineTokens) >= 4:
                        activeMaterial.diffuseColor = (
                            float(lineTokens[1]),
                            float(lineTokens[2]),
                            float(lineTokens[3]),
                        )
                    elif directive == "Ka" and len(lineTokens) >= 4:
                        activeMaterial.ambientColor = (
                            float(lineTokens[1]),
                            float(lineTokens[2]),
                            float(lineTokens[3]),
                        )
                    elif directive == "Ks" and len(lineTokens) >= 4:
                        activeMaterial.specularColor = (
                            float(lineTokens[1]),
                            float(lineTokens[2]),
                            float(lineTokens[3]),
                        )
                    elif directive == "Ns" and len(lineTokens) >= 2:
                        activeMaterial.shininessExponent = float(lineTokens[1])
                    elif directive == "illum" and len(lineTokens) >= 2:
                        activeMaterial.illuminationModel = int(lineTokens[1])

        return parsedMaterials

    @classmethod
    def loadObjModel(cls, objFilePath: str) -> MeshModel:
        """Считывает 3D-модель из .obj и подгружает .mtl."""
        loadedModel = MeshModel(sourceFilePath=objFilePath)
        modelDirectory = os.path.dirname(os.path.abspath(objFilePath))

        activeMaterialName: Optional[str] = None
        activeObjectName: str = "DefaultObject"

        with open(objFilePath, "r", encoding="utf-8", errors="replace") as objFile:
            for rawLine in objFile:
                cleanedLine = rawLine.strip()
                if not cleanedLine or cleanedLine.startswith("#"):
                    continue

                if "#" in cleanedLine:
                    cleanedLine = cleanedLine.split("#", 1)[0].strip()

                lineTokens = cleanedLine.split()
                if not lineTokens:
                    continue

                directive = lineTokens[0]

                if directive == "mtllib" and len(lineTokens) >= 2:
                    mtlFilename = " ".join(lineTokens[1:])
                    loadedModel.materialLibraryFilename = mtlFilename
                    mtlFullPath = os.path.join(modelDirectory, mtlFilename)
                    loadedModel.materials.update(cls.parseMaterialLibrary(mtlFullPath))

                elif directive == "o" and len(lineTokens) >= 2:
                    activeObjectName = " ".join(lineTokens[1:])

                elif directive == "usemtl" and len(lineTokens) >= 2:
                    activeMaterialName = lineTokens[1]

                elif directive == "v" and len(lineTokens) >= 4:
                    coordX = float(lineTokens[1])
                    coordY = float(lineTokens[2])
                    coordZ = float(lineTokens[3])
                    loadedModel.vertices.append((coordX, coordY, coordZ))

                elif directive == "f" and len(lineTokens) >= 4:
                    faceIndices: List[int] = []
                    for faceToken in lineTokens[1:]:
                        vertexIndexStr = faceToken.split("/")[0]
                        rawVertexIndex = int(vertexIndexStr)
                        if rawVertexIndex > 0:
                            faceIndices.append(rawVertexIndex - 1)
                        else:
                            faceIndices.append(len(loadedModel.vertices) + rawVertexIndex)

                    loadedModel.faces.append(
                        PolygonFace(
                            vertexIndices=faceIndices,
                            assignedMaterialName=activeMaterialName,
                            parentObjectName=activeObjectName,
                        )
                    )

        return loadedModel

    @staticmethod
    def saveObjWithMaterials(meshModel: MeshModel, targetObjPath: str) -> None:
        """Сохраняет 3D-модель в .obj и файл .mtl."""
        targetDirectory = os.path.dirname(os.path.abspath(targetObjPath))
        baseFileName = os.path.splitext(os.path.basename(targetObjPath))[0]
        mtlFileName = f"{baseFileName}.mtl"
        targetMtlPath = os.path.join(targetDirectory, mtlFileName)

        if meshModel.materials:
            with open(targetMtlPath, "w", encoding="utf-8") as mtlFile:
                for material in meshModel.materials.values():
                    mtlFile.write(f"\nnewmtl {material.materialName}\n")
                    mtlFile.write(
                        f"Ka {material.ambientColor[0]:.4f} "
                        f"{material.ambientColor[1]:.4f} "
                        f"{material.ambientColor[2]:.4f}\n"
                    )
                    mtlFile.write(
                        f"Kd {material.diffuseColor[0]:.4f} "
                        f"{material.diffuseColor[1]:.4f} "
                        f"{material.diffuseColor[2]:.4f}\n"
                    )
                    mtlFile.write(
                        f"Ks {material.specularColor[0]:.4f} "
                        f"{material.specularColor[1]:.4f} "
                        f"{material.specularColor[2]:.4f}\n"
                    )
                    mtlFile.write(f"Ns {material.shininessExponent:.1f}\n")
                    mtlFile.write(f"illum {material.illuminationModel}\n")

        with open(targetObjPath, "w", encoding="utf-8") as objFile:
            if meshModel.materials:
                objFile.write(f"mtllib {mtlFileName}\n")

            for coordX, coordY, coordZ in meshModel.vertices:
                objFile.write(f"v {coordX:.6f} {coordY:.6f} {coordZ:.6f}\n")

            previousObjectName: Optional[str] = None
            previousMaterialName: Optional[str] = None

            for polygonFace in meshModel.faces:
                if polygonFace.parentObjectName != previousObjectName:
                    objFile.write(f"\no {polygonFace.parentObjectName}\n")
                    previousObjectName = polygonFace.parentObjectName

                if polygonFace.assignedMaterialName and polygonFace.assignedMaterialName != previousMaterialName:
                    objFile.write(f"usemtl {polygonFace.assignedMaterialName}\n")
                    previousMaterialName = polygonFace.assignedMaterialName

                formattedVertices = " ".join(str(idx + 1) for idx in polygonFace.vertexIndices)
                objFile.write(f"f {formattedVertices}\n")