from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QComboBox,
    QGroupBox,
    QTextEdit,
)

from graphicsViewportWidget import InteractiveGraphicsCanvas
from UiStyles import UiStyles


class ComputerGraphicsMainWindow(QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная работа №13")
        self.resize(1180, 720)

        self.setupUserInterface()
        self.setStyleSheet(UiStyles.getDarkThemeStyleSheet())

    def setupUserInterface(self):
        centralContainer = QWidget(self)
        self.setCentralWidget(centralContainer)

        rootLayout = QHBoxLayout(centralContainer)
        rootLayout.setContentsMargins(12, 12, 12, 12)
        rootLayout.setSpacing(12)

        self.leftControlPanel = QWidget()
        self.leftControlPanel.setFixedWidth(280)
        self.leftControlPanel.setObjectName("LeftControlPanel")

        panelVerticalLayout = QVBoxLayout(self.leftControlPanel)
        panelVerticalLayout.setContentsMargins(0, 0, 0, 0)
        panelVerticalLayout.setSpacing(12)

        self.parametersGroupBox = QGroupBox("Параметры отсечения")
        self.parametersGroupBox.setObjectName("ParametersGroupBox")

        groupLayout = QVBoxLayout(self.parametersGroupBox)
        groupLayout.setContentsMargins(14, 18, 14, 14)
        groupLayout.setSpacing(10)

        self.statusVerticesLabel = QLabel("Вершин многоугольника: 0")
        self.statusVerticesLabel.setObjectName("InfoStatusLabel")
        groupLayout.addWidget(self.statusVerticesLabel)

        self.inputTargetSelector = QComboBox()
        self.inputTargetSelector.addItem("Многоугольник", "SubjectPolygon")
        self.inputTargetSelector.addItem("Выпуклое окно", "ClippingWindow")
        self.inputTargetSelector.currentIndexChanged.connect(self.onInputTargetChanged)
        groupLayout.addWidget(self.inputTargetSelector)

        self.executeClippingButton = QPushButton("Выполнить отсечение")
        self.executeClippingButton.clicked.connect(self.onExecuteClippingClicked)
        groupLayout.addWidget(self.executeClippingButton)

        self.loadExampleButton = QPushButton("Пример работы")
        self.loadExampleButton.clicked.connect(self.onLoadExampleClicked)
        groupLayout.addWidget(self.loadExampleButton)

        self.resetModelButton = QPushButton("Сбросить модель")
        self.resetModelButton.clicked.connect(self.onResetModelClicked)
        groupLayout.addWidget(self.resetModelButton)

        panelVerticalLayout.addWidget(self.parametersGroupBox)

        self.detailsLogTextEdit = QTextEdit()
        self.detailsLogTextEdit.setReadOnly(True)
        self.detailsLogTextEdit.setObjectName("DetailsLogTextEdit")
        panelVerticalLayout.addWidget(self.detailsLogTextEdit)

        self.graphicsCanvasWidget = InteractiveGraphicsCanvas(self)

        rootLayout.addWidget(self.leftControlPanel, stretch=0)
        rootLayout.addWidget(self.graphicsCanvasWidget, stretch=1)

        self.refreshInspectorView()

    def onInputTargetChanged(self, selectedIndex: int):
        self.graphicsCanvasWidget.activeInputMode = (
            self.inputTargetSelector.currentData()
        )
        self.refreshInspectorView()

    def onExecuteClippingClicked(self):
        self.graphicsCanvasWidget.performManualClipping()
        self.refreshInspectorView()

    def onLoadExampleClicked(self):
        self.graphicsCanvasWidget.loadExampleShapes()
        self.refreshInspectorView()

    def onResetModelClicked(self):
        self.graphicsCanvasWidget.resetAllShapes()
        self.refreshInspectorView()

    def refreshInspectorView(self):
        subjectCount = len(self.graphicsCanvasWidget.subjectPolygonVertices)
        clippingCount = len(self.graphicsCanvasWidget.clippingWindowVertices)
        resultCount = len(self.graphicsCanvasWidget.clippedResultVertices)

        self.statusVerticesLabel.setText(f"Вершин многоугольника: {subjectCount}")

        logMessage = (
            f"Текущий режим ввода:\n"
            f"→ {self.inputTargetSelector.currentText()}\n\n"
            f"Данные сцены:\n"
            f"• Вершин фигуры: {subjectCount}\n"
            f"• Вершин отсекателя: {clippingCount}\n"
            f"• Вершин результата: {resultCount}\n\n"
            f"Управление мышью:\n"
            f"• ЛКМ: добавить / перетащить вершину\n"
            f"• ПКМ: удалить вершину\n\n"
            f"Нажмите «Выполнить отсечение» для вычисления пересечения и заливки."
        )
        self.detailsLogTextEdit.setPlainText(logMessage)