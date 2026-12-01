# Если не установлен PyQt, напишите в терминале: pip install PyQt6 numpy

import sys
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication
from mainWindow import ComputerGraphicsMainWindow


if __name__ == "__main__":
        application = QApplication(sys.argv)

        defaultAppFont = QFont("Segoe UI", 10)
        application.setFont(defaultAppFont)
        
        mainWindow = ComputerGraphicsMainWindow()
        mainWindow.show()
        sys.exit(application.exec())