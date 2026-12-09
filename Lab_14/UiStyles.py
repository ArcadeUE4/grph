class UiStyles:
    """Стили оформления пользовательского интерфейса"""

    @staticmethod
    def getDarkThemeStyleSheet() -> str:
        return """
            QMainWindow {
                background-color: #212121;
            }
            #RightControlPanel {
                background-color: #212121;
                border-left: 1px solid #3c3c3c;
            }
            #ParametersGroupBox {
                border: 1px solid #484848;
                border-radius: 6px;
                margin-top: 10px;
                font-size: 10pt;
                color: #e0e0e0;
                font-family: 'Segoe UI', sans-serif;
            }
            #ParametersGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 6px;
                left: 10px;
                color: #e0e0e0;
            }
            #InfoStatusLabel {
                color: #cccccc;
                font-size: 9pt;
                padding-bottom: 2px;
            }
            QComboBox, QSpinBox {
                background-color: #2b2b2b;
                color: #f0f0f0;
                border: 1px solid #444444;
                border-radius: 5px;
                padding: 6px 10px;
                font-size: 9pt;
            }
            QComboBox QAbstractItemView {
                background-color: #2b2b2b;
                color: #f0f0f0;
                selection-background-color: #484848;
                font-size: 9pt;
            }
            QComboBox::drop-down {
                border: none;
            }
            QPushButton {
                background-color: #383838;
                color: #ffffff;
                font-size: 9pt;
                border: 1px solid #4e4e4e;
                border-radius: 6px;
                padding: 8px 12px;
                font-family: 'Segoe UI', sans-serif;
            }
            QPushButton:hover {
                background-color: #484848;
                border: 1px solid #606060;
            }
            QPushButton:pressed {
                background-color: #262626;
                border: 1px solid #3a3a3a;
            }
            #DetailsLogTextEdit {
                background-color: #2b2b2b;
                color: #cccccc;
                border: 1px solid #3c3c3c;
                border-radius: 6px;
                font-family: 'Segoe UI', Consolas, monospace;
                font-size: 9pt;
                padding: 8px;
            }
        """