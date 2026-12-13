from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class MaterialDefinition:
    """Описание материала из библиотеки .mtl."""
    materialName: str
    diffuseColor: Tuple[float, float, float] = (0.75, 0.75, 0.75)   # Kd 
    ambientColor: Tuple[float, float, float] = (0.10, 0.10, 0.10)   # Ka
    specularColor: Tuple[float, float, float] = (0.20, 0.20, 0.20)  # Ks
    shininessExponent: float = 30.0                                 # Ns
    illuminationModel: int = 2                                      # illum

    def toRgb255(self) -> Tuple[int, int, int]:
        """Перевод диффузного цвета Kd из диапазона [0..1] в [0..255]."""
        redChannel = max(0, min(255, int(round(self.diffuseColor[0] * 255))))
        greenChannel = max(0, min(255, int(round(self.diffuseColor[1] * 255))))
        blueChannel = max(0, min(255, int(round(self.diffuseColor[2] * 255))))
        return (redChannel, greenChannel, blueChannel)


@dataclass
class PolygonFace:
    """Полигон 3D-модели."""
    vertexIndices: List[int]
    assignedMaterialName: Optional[str] = None
    parentObjectName: str = "DefaultObject"


@dataclass
class MeshModel:
    """3D-модель, загруженная из .obj вместе с .mtl."""
    vertices: List[Tuple[float, float, float]] = field(default_factory=list)
    faces: List[PolygonFace] = field(default_factory=list)
    materials: Dict[str, MaterialDefinition] = field(default_factory=dict)
    materialLibraryFilename: Optional[str] = None
    sourceFilePath: Optional[str] = None

    def getFaceColorRgb(self, polygonFace: PolygonFace) -> Tuple[int, int, int]:
        """Возвращает RGB-цвет грани на основе привязанного материала."""
        if polygonFace.assignedMaterialName and polygonFace.assignedMaterialName in self.materials:
            return self.materials[polygonFace.assignedMaterialName].toRgb255()
        return (180, 180, 180)