# -*- coding: utf-8 -*-
"""程序入口：双击运行 / 命令行 `python main.py` 启动。"""
import sqlite3
import sys

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QFont

from database import DB_PATH, init_db
from widgets.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("电脑零件仓库管理系统")
    app.setStyle("Fusion")
    font = QFont("Microsoft YaHei UI", 10)
    font.setPointSizeF(10.5)
    app.setFont(font)

    # 初始化数据库。如果程序被装进没有写入权限的文件夹（典型是 C:\Program Files），
    # 数据库建不出来，这里直接弹窗把原因和人话修法说清楚，而不是一闪就没了。
    try:
        init_db()
    except (sqlite3.Error, OSError):
        QMessageBox.critical(
            None,
            "无法保存数据",
            "程序所在的文件夹没有写入权限，库存数据存不进去。\n\n"
            f"数据文件应该放在：{DB_PATH}\n\n"
            "请把程序换一个文件夹重新安装（例如 D 盘自己建的文件夹），"
            "不要安装在 C:\\Program Files 这类系统目录里。",
        )
        sys.exit(1)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
