import sys
from pathlib import Path

from dotenv import load_dotenv
from PySide6.QtWidgets import QApplication

from ui.dashboard import MainWindow


def main():
    load_dotenv(Path(__file__).with_name('.env'))
    app = QApplication(sys.argv)
    app.setApplicationName('JARCOK')
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
