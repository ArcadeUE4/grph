from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QFileDialog
from GraphicsCanvas import GraphicsCanvas
from InspectorPanel import InspectorPanel
from ObjExporter import ObjExporter
from SceneGenerator import SceneGenerator
from UiStyles import UiStyles
from WarnockEngine import WarnockEngine


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная работа №14")
        self.resize(1200, 780)

        self.AlgorithmEngine = WarnockEngine()

        self.setStyleSheet(UiStyles.getDarkThemeStyleSheet())
        self.InitializeUserInterface()
        self.ConnectSignals()

        self.LoadPresetByIndex(0)

    def InitializeUserInterface(self) -> None:
        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)

        rootLayout = QHBoxLayout(centralWidget)
        rootLayout.setContentsMargins(0, 0, 0, 0)
        rootLayout.setSpacing(0)

        self.GraphicsArea = GraphicsCanvas(self)
        self.InspectorSidePanel = InspectorPanel(self)

        rootLayout.addWidget(self.GraphicsArea, stretch=1)
        rootLayout.addWidget(self.InspectorSidePanel)

    def ConnectSignals(self) -> None:
        self.InspectorSidePanel.PresetChangedSignal.connect(self.LoadPresetByIndex)
        self.InspectorSidePanel.NextStepRequestedSignal.connect(self.HandleSingleStep)
        self.InspectorSidePanel.RunCompleteRequestedSignal.connect(self.HandleRunComplete)
        self.InspectorSidePanel.ResetRequestedSignal.connect(self.HandleReset)
        self.InspectorSidePanel.WindowSizeChangedSignal.connect(self.HandleWindowSizeChanged)
        self.InspectorSidePanel.MinResolutionChangedSignal.connect(self.HandleMinResolutionChanged)
        self.InspectorSidePanel.ExportObjRequestedSignal.connect(self.HandleExportObj)

    def LoadPresetByIndex(self, presetIndex: int) -> None:
        if presetIndex == 0:
            polygons = SceneGenerator.CreateVariantTwelvePolygons()
        elif presetIndex == 1:
            polygons = SceneGenerator.CreateOverlappingRing()
        else:
            polygons = SceneGenerator.CreateRandomPolygons()

        self.AlgorithmEngine.SetPolygons(polygons)
        self.GraphicsArea.SetPolygons(polygons)
        self.HandleReset()

    def HandleWindowSizeChanged(self, newDimension: int) -> None:
        self.GraphicsArea.SetOutputWindowDimensions(float(newDimension), float(newDimension))
        self.HandleReset()

    def HandleMinResolutionChanged(self, newResolution: int) -> None:
        self.AlgorithmEngine.SetMinResolution(float(newResolution))

    def HandleReset(self) -> None:
        self.InspectorSidePanel.ClearLog()
        statusMessage = self.AlgorithmEngine.Reset(self.GraphicsArea.ActiveWarnockWindow)
        self.GraphicsArea.SetSubdividedRegions([])
        self.InspectorSidePanel.AppendLog(statusMessage)

    def HandleSingleStep(self) -> None:
        _, message = self.AlgorithmEngine.ExecuteSingleStep()
        if message:
            self.InspectorSidePanel.AppendLog(message)
        self.GraphicsArea.SetSubdividedRegions(self.AlgorithmEngine.GetAllRegionsForRender())

    def HandleRunComplete(self) -> None:
        _, logs = self.AlgorithmEngine.ExecuteAllSteps()
        for msg in logs:
            self.InspectorSidePanel.AppendLog(msg)
        self.GraphicsArea.SetSubdividedRegions(self.AlgorithmEngine.GetAllRegionsForRender())

    def HandleExportObj(self, extrudeToVolume: bool) -> None:
        selectedPath, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить сцену в формат OBJ",
            "Warnock.obj",
            "Wavefront OBJ (*.obj)"
        )
        if not selectedPath:
            return

        resultMessage = ObjExporter.ExportToObjFile(
            filePath=selectedPath,
            polygonsList=self.AlgorithmEngine.ScenePolygons,
            extrudeToVolume=extrudeToVolume
        )
        self.InspectorSidePanel.AppendLog(f"Файл сохранён")
        self.InspectorSidePanel.AppendLog(resultMessage)