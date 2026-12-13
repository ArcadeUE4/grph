# Если не установлен PyQt, напишите в терминале: pip install PyQt6 numpy


import sys
from PyQt6.QtWidgets import QApplication
from MainWindow import MainWindow


def RunApplication() -> None:
    qtApp = QApplication(sys.argv)
    applicationWindow = MainWindow()
    applicationWindow.show()
    sys.exit(qtApp.exec())


if __name__ == "__main__":
    RunApplication()