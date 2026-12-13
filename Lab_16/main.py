# Если не установлен PyQt, напишите в терминале: pip install PyQt6 numpy

import sys
from PyQt6.QtWidgets import QApplication
from MainWindow import MainWindow


def runApplication() -> None:
    qtApplication = QApplication(sys.argv)
    qtApplication.setStyle("Fusion")
    primaryWindow = MainWindow()
    primaryWindow.show()
    sys.exit(qtApplication.exec())


if __name__ == "__main__":
    runApplication()