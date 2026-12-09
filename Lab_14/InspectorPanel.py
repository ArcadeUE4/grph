from typing import Optional
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QPushButton, QSpinBox, QTextEdit, 
    QFrame, QComboBox, QAbstractSpinBox,
)


class InspectorPanel(QWidget):
    """Правая панель управления в тёмной графитовой теме."""

    PresetChangedSignal = pyqtSignal(int)
    NextStepRequestedSignal = pyqtSignal()
    RunCompleteRequestedSignal = pyqtSignal()
    ResetRequestedSignal = pyqtSignal()
    WindowSizeChangedSignal = pyqtSignal(int)
    MinResolutionChangedSignal = pyqtSignal(int)

    def __init__(self, parentWidget: Optional[QWidget] = None):
        super().__init__(parentWidget)
        self.setObjectName("RightInspectorPanel")
        self.setFixedWidth(330)
        self.BuildUserInterface()

    def BuildUserInterface(self) -> None:
        inspectorLayout = QVBoxLayout(self)
        inspectorLayout.setContentsMargins(14, 14, 14, 14)
        inspectorLayout.setSpacing(12)

        # Параметры алгоритма 
        topCard = QFrame()
        topCard.setObjectName("ControlCard")
        topCardLayout = QVBoxLayout(topCard)
        topCardLayout.setContentsMargins(12, 12, 12, 12)
        topCardLayout.setSpacing(10)

        titleLabel = QLabel("Параметры алгоритма Варнока")
        titleLabel.setObjectName("CardTitleLabel")
        topCardLayout.addWidget(titleLabel)

        self.PresetSelectorCombo = QComboBox()
        self.PresetSelectorCombo.addItems([
            "12 многоугольников",
            "Тест перекрытия",
            "Случайное расположение"
        ])
        self.PresetSelectorCombo.currentIndexChanged.connect(self.PresetChangedSignal.emit)
        topCardLayout.addWidget(self.PresetSelectorCombo)

        self.ExecuteNextStepButton = QPushButton("Следующий шаг деления")
        self.ExecuteNextStepButton.clicked.connect(self.NextStepRequestedSignal.emit)
        topCardLayout.addWidget(self.ExecuteNextStepButton)

        self.RunCompleteExecutionButton = QPushButton("Выполнить разбиение")
        self.RunCompleteExecutionButton.clicked.connect(self.RunCompleteRequestedSignal.emit)
        topCardLayout.addWidget(self.RunCompleteExecutionButton)

        self.ResetExecutionButton = QPushButton("Сбросить модель")
        self.ResetExecutionButton.clicked.connect(self.ResetRequestedSignal.emit)
        topCardLayout.addWidget(self.ResetExecutionButton)

        inspectorLayout.addWidget(topCard)

        # Настройки окна вывода 
        settingsCard = QFrame()
        settingsCard.setObjectName("ControlCard")
        settingsCardLayout = QVBoxLayout(settingsCard)
        settingsCardLayout.setContentsMargins(12, 12, 12, 12)
        settingsCardLayout.setSpacing(8)

        settingsTitle = QLabel("Настройки окна вывода")
        settingsTitle.setObjectName("CardTitleLabel")
        settingsCardLayout.addWidget(settingsTitle)

        windowSizeLabel = QLabel("Размер окна вывода ")
        self.WindowSizeInputBox = QSpinBox()
        self.WindowSizeInputBox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.WindowSizeInputBox.setRange(100, 800)
        self.WindowSizeInputBox.setSingleStep(40)
        self.WindowSizeInputBox.setValue(440)
        self.WindowSizeInputBox.valueChanged.connect(self.WindowSizeChangedSignal.emit)
        settingsCardLayout.addWidget(windowSizeLabel)
        settingsCardLayout.addWidget(self.WindowSizeInputBox)

        resolutionLimitLabel = QLabel("Минимальный предел дробления")
        self.MinResolutionInputBox = QSpinBox()
        self.MinResolutionInputBox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.MinResolutionInputBox.setRange(1, 32)
        self.MinResolutionInputBox.setValue(4)
        self.MinResolutionInputBox.valueChanged.connect(self.MinResolutionChangedSignal.emit)
        settingsCardLayout.addWidget(resolutionLimitLabel)
        settingsCardLayout.addWidget(self.MinResolutionInputBox)

        inspectorLayout.addWidget(settingsCard)

        # Сообщения выполнения 
        infoCard = QFrame()
        infoCard.setObjectName("ControlCard")
        infoCardLayout = QVBoxLayout(infoCard)
        infoCardLayout.setContentsMargins(12, 12, 12, 12)
        infoCardLayout.setSpacing(6)

        infoTitle = QLabel("Сообщения выполнения")
        infoTitle.setObjectName("CardTitleLabel")
        infoCardLayout.addWidget(infoTitle)

        self.ExecutionLogTextEdit = QTextEdit()
        self.ExecutionLogTextEdit.setReadOnly(True)
        infoCardLayout.addWidget(self.ExecutionLogTextEdit)

        instructionsLabel = QLabel(
            "Управление:\n"
            "Колёсико мыши - изменение масштаба\n"
            "Зелёная штриховая рамка - окно вывода"
        )
        instructionsLabel.setStyleSheet("color: #71717A; font-size: 11px; margin-top: 4px;")
        infoCardLayout.addWidget(instructionsLabel)

        inspectorLayout.addWidget(infoCard, stretch=1)

    def AppendLog(self, messageText: str) -> None:
        self.ExecutionLogTextEdit.append(messageText)

    def ClearLog(self) -> None:
        self.ExecutionLogTextEdit.clear()