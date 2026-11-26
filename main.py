# -*- coding: utf-8 -*-
"""程序入口：双击运行 / 命令行 `python main.py` 启动。"""
import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from database import init_db
from widgets.main_window import MainWindow


def main():
    init_db()
    app = QApplication(sys.argv)
    app.setApplicationName("电脑零件仓库管理系统")
    app.setStyle("Fusion")
    font = QFont("Microsoft YaHei UI", 10)
    font.setPointSizeF(10.5)
    app.setFont(font)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
