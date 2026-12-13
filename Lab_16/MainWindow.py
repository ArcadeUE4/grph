from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ModelViewportCanvas import ModelViewportCanvas
from ObjMtlParser import ObjMtlStorage
from UiStyles import UiStyles


class MainWindow(QMainWindow):
    """Главное окно программы просмотра 3D-моделей."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная работа №16")
        self.resize(900, 680)

        rootContainerWidget = QWidget(self)
        self.setCentralWidget(rootContainerWidget)

        rootVerticalLayout = QVBoxLayout(rootContainerWidget)
        rootVerticalLayout.setContentsMargins(20, 20, 20, 20)
        rootVerticalLayout.setSpacing(16)

        topActionBarLayout = QHBoxLayout()
        topActionBarLayout.setSpacing(60)

        self.saveFileButton = QPushButton("Сохранить файл")
        self.saveFileButton.setMinimumHeight(52)
        self.saveFileButton.setCursor(Qt.CursorShape.PointingHandCursor)
        self.saveFileButton.clicked.connect(self.handleSaveFileAction)

        self.openFileButton = QPushButton("Открыть файл")
        self.openFileButton.setMinimumHeight(52)
        self.openFileButton.setCursor(Qt.CursorShape.PointingHandCursor)
        self.openFileButton.clicked.connect(self.handleOpenFileAction)

        topActionBarLayout.addWidget(self.saveFileButton)
        topActionBarLayout.addWidget(self.openFileButton)

        self.modelViewportCanvas = ModelViewportCanvas(self)

        rootVerticalLayout.addLayout(topActionBarLayout)
        rootVerticalLayout.addWidget(self.modelViewportCanvas, stretch=1)

        styleHints = QApplication.styleHints()
        styleHints.colorSchemeChanged.connect(self.handleSystemColorSchemeChanged)
        self.handleSystemColorSchemeChanged(styleHints.colorScheme())

    def handleSystemColorSchemeChanged(self, colorScheme: Qt.ColorScheme) -> None:
        isDarkTheme = colorScheme == Qt.ColorScheme.Dark

        self.setStyleSheet(UiStyles.getMainWindowStylesheet(isDarkTheme))

        buttonStylesheet = UiStyles.getActionButtonStylesheet(isDarkTheme)
        self.saveFileButton.setStyleSheet(buttonStylesheet)
        self.openFileButton.setStyleSheet(buttonStylesheet)

        self.modelViewportCanvas.applyColorTheme(isDark=isDarkTheme)

    def handleOpenFileAction(self) -> None:
        selectedFilePath, _ = QFileDialog.getOpenFileName(
            self,
            "Открыть 3D-модель",
            "",
            "Wavefront OBJ (*.obj)",
        )
        if not selectedFilePath:
            return

        try:
            loadedMeshModel = ObjMtlStorage.loadObjModel(selectedFilePath)
            self.modelViewportCanvas.setMeshModel(loadedMeshModel)
        except Exception as loadError:
            QMessageBox.critical(
                self,
                "Ошибка чтения файла",
                f"Не удалось загрузить модель:\n{loadError}",
            )

    def handleSaveFileAction(self) -> None:
        activeMeshModel = self.modelViewportCanvas.activeModel
        if not activeMeshModel or not activeMeshModel.vertices:
            QMessageBox.information(self, "Внимание", "Откройте 3D-модель для сохранения.")
            return

        targetFilePath, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить модель OBJ и материалы MTL",
            "model_export.obj",
            "Wavefront OBJ (*.obj)",
        )
        if not targetFilePath:
            return

        try:
            if not targetFilePath.lower().endswith(".obj"):
                targetFilePath += ".obj"
            ObjMtlStorage.saveObjWithMaterials(activeMeshModel, targetFilePath)
            QMessageBox.information(self, "Внимание", "Модель и материалы сохранены")
        except Exception as saveError:
            QMessageBox.critical(
                self,
                "Ошибка сохранения",
                f"Не удалось сохранить файл:\n{saveError}",
            )