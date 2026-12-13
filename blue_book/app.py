"""Application entry point. Importing blue_book_engine never reaches this module."""
import sys
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from .gui.window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Blue_Book")
    app.setApplicationDisplayName("Blue_Book")
    app.setOrganizationName("Blue_Book")
    app.setDesktopFileName("Blue_Book")
    app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent.parent / "assets/Blue_Book.svg")))
    window = MainWindow()
    window.show()
    if len(sys.argv) > 1:
        QTimer.singleShot(0, lambda: window.open_path(Path(sys.argv[1])))
    return app.exec()
