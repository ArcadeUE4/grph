from PyQt6.QtGui import QColor


class UiStyles:

    @staticmethod
    def getMainWindowStylesheet(isDarkTheme: bool) -> str:
        if isDarkTheme:
            return """
                QMainWindow, QWidget {
                    background-color: #141414;
                    color: #e6e6e6;
                }
            """
        return """
            QMainWindow, QWidget {
                background-color: #f5f5f5;
                color: #111111;
            }
        """

    @staticmethod
    def getActionButtonStylesheet(isDarkTheme: bool) -> str:
        if isDarkTheme:
            return """
                QPushButton {
                    background-color: #252526;
                    border: 1px solid #3e3e42;
                    border-radius: 6px;
                    font-size: 14px;
                    color: #f0f0f0;
                }
                QPushButton:hover {
                    background-color: #323234;
                    border: 1px solid #55555a;
                }
                QPushButton:pressed {
                    background-color: #1c1c1e;
                }
            """
        return """
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #222222;
                border-radius: 6px;
                font-size: 14px;
                color: #111111;
            }
            QPushButton:hover {
                background-color: #f0f4f8;
            }
            QPushButton:pressed {
                background-color: #e0e7ef;
            }
        """

    @staticmethod
    def getViewportCanvasStylesheet(isDarkTheme: bool) -> str:
        if isDarkTheme:
            return """
                ModelViewportCanvas {
                    background-color: #1e1e1e;
                    border: 1px solid #3c3c3c;
                    border-radius: 6px;
                }
            """
        return """
            ModelViewportCanvas {
                background-color: #ffffff;
                border: 1px solid #222222;
                border-radius: 6px;
            }
        """

    @staticmethod
    def getCanvasColors(isDarkTheme: bool) -> dict[str, QColor]:
        if isDarkTheme:
            return {
                "primaryText": QColor("#d4d4d4"),
                "secondaryText": QColor("#9a9a9a"),
                "wireframe": QColor(15, 15, 15, 170),
            }
        return {
            "primaryText": QColor("#333333"),
            "secondaryText": QColor("#666666"),
            "wireframe": QColor(30, 30, 30, 140),
        }