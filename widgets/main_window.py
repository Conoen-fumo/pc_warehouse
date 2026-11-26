# -*- coding: utf-8 -*-
import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QListWidget, QStackedWidget, QFrame,
)

from database import get_overview
from widgets.anim import fade_in_widget
from widgets.product_page import ProductPage
from widgets.category_page import CategoryPage
from widgets.record_page import RecordPage
from widgets.stats_page import StatsPage
from widgets.snake_game import SnakeGameDialog


class ClickableFrame(QFrame):
    """可点击的 QFrame（用于隐藏彩蛋入口）。"""

    clicked = Signal()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


STYLE = """
/* ================= 现代浅色主题 · 靛蓝紫 ================= */

QMainWindow { background: #f5f6fa; }
QWidget { color: #0f172a; }

QToolTip {
    background: #1e293b; color: #ffffff; border: none;
    padding: 5px 9px; border-radius: 6px;
}

/* ---------- 左侧栏 ---------- */
#sidebar { background: #ffffff; border-right: 1px solid #eceef4; }
#logoText { font-size: 17px; font-weight: 700; color: #0f172a; }
#logoSub { font-size: 12px; color: #94a3b8; }

#nav { background: transparent; border: none; outline: none; }
#nav::item {
    height: 42px; margin: 2px 14px; padding-left: 14px;
    border-radius: 10px; color: #475569; font-size: 14px;
}
#nav::item:hover:!selected { background: #f1f5f9; }
#nav::item:selected { background: #eef2ff; color: #4f46e5; font-weight: 600; }

#sideInfo { background: #f8fafc; border-radius: 12px; }
#sideInfoLabel { color: #64748b; font-size: 12px; }
#sideInfoValue { color: #0f172a; font-size: 16px; font-weight: 700; }

/* ---------- 页面标题 ---------- */
#pageTitle { font-size: 24px; font-weight: 700; color: #0f172a; }
#pageSub { font-size: 13px; color: #64748b; }
#sectionTitle { font-size: 14px; font-weight: 600; color: #334155; }
#hintText { color: #64748b; font-size: 12px; }

/* ---------- 卡片 ---------- */
#card { background: #ffffff; border: 1px solid #eceef4; border-radius: 14px; }
#statCard { background: #ffffff; border: 1px solid #eceef4; border-radius: 16px; }
#cardLabel { color: #64748b; font-size: 12px; }
#cardValue { color: #0f172a; font-size: 26px; font-weight: 700; }
#badge {
    background: #f1f5f9; color: #475569; border-radius: 10px;
    font-size: 11px; padding: 1px 8px;
}

/* ---------- 按钮 ---------- */
QPushButton {
    background: #ffffff; color: #334155; border: 1px solid #e2e8f0;
    padding: 7px 14px; border-radius: 10px; font-size: 13px;
}
QPushButton:hover { background: #f8fafc; border-color: #cbd5e1; }
QPushButton:pressed { background: #f1f5f9; }
QPushButton:disabled { background: #f8fafc; color: #cbd5e1; border-color: #eef2f7; }

QPushButton#primary { background: #4f46e5; color: #ffffff; border: 1px solid #4f46e5; }
QPushButton#primary:hover { background: #4338ca; border-color: #4338ca; }
QPushButton#primary:pressed { background: #3730a3; }
QPushButton#primary:disabled { background: #c7d2fe; border-color: #c7d2fe; color: #eef2ff; }

QPushButton#ghost { background: transparent; border: 1px solid transparent; color: #475569; }
QPushButton#ghost:hover { background: #f1f5f9; }

QPushButton#danger { background: transparent; border: 1px solid transparent; color: #dc2626; }
QPushButton#danger:hover { background: #fef2f2; }
QPushButton#danger:disabled { background: transparent; color: #cbd5e1; }

QPushButton#success { background: #ecfdf5; border: 1px solid #d1fae5; color: #047857; }
QPushButton#success:hover { background: #d1fae5; }
QPushButton#success:disabled { background: #f8fafc; border-color: #eef2f7; color: #cbd5e1; }

/* ---------- 输入控件 ---------- */
QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit {
    background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px;
    padding: 7px 12px; color: #0f172a;
    selection-background-color: #c7d2fe; selection-color: #1e1b4b;
}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
    border: 1px solid #4f46e5;
}
QComboBox::drop-down { border: none; width: 26px; }
QComboBox QAbstractItemView {
    background: #ffffff; border: 1px solid #eceef4; border-radius: 10px;
    padding: 6px; outline: none;
    selection-background-color: #eef2ff; selection-color: #4f46e5;
}

QCheckBox { color: #475569; font-size: 13px; spacing: 8px; }
QCheckBox::indicator {
    width: 17px; height: 17px; border: 1px solid #cbd5e1;
    border-radius: 5px; background: #ffffff;
}
QCheckBox::indicator:hover { border-color: #a5b4fc; }
QCheckBox::indicator:checked { background: #4f46e5; border-color: #4f46e5; }

/* ---------- 表格 ---------- */
QTableWidget { background: transparent; border: none; gridline-color: transparent; }
QTableWidget::item { border: none; padding: 0px; }
QHeaderView { background: transparent; }
QHeaderView::section {
    background: transparent; color: #64748b; border: none;
    border-bottom: 1px solid #eceef4; padding: 6px 12px;
    font-size: 12px; font-weight: 600;
}
QTableCornerButton::section { background: transparent; border: none; }

/* ---------- 列表 ---------- */
QListWidget { background: transparent; border: none; outline: none; }
QListWidget::item { border-radius: 10px; margin: 2px 4px; }
QListWidget::item:hover { background: #f8fafc; }
QListWidget::item:selected { background: #eef2ff; }

/* ---------- 滚动条 ---------- */
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #d7dbe4; border-radius: 5px; min-height: 32px; }
QScrollBar::handle:vertical:hover { background: #b8bfcc; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: #d7dbe4; border-radius: 5px; min-width: 32px; }
QScrollBar:horizontal:hover { background: transparent; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }

/* ---------- 弹窗 ---------- */
QDialog { background: #f8fafc; }
QDialog QLabel { color: #475569; }
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("电脑零件仓库管理系统")
        self.resize(1300, 840)
        self.setMinimumSize(1080, 700)
        self.setStyleSheet(STYLE)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ---------- 左侧栏 ----------
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(236)
        sv = QVBoxLayout(sidebar)
        sv.setContentsMargins(0, 20, 0, 16)
        sv.setSpacing(0)

        logo = QHBoxLayout()
        logo.setContentsMargins(20, 0, 20, 0)
        logo.setSpacing(10)
        logo_icon = QLabel("🧩")
        logo_icon.setStyleSheet("font-size: 24px;")
        logo_text = QVBoxLayout()
        logo_text.setSpacing(0)
        title = QLabel("零件仓库")
        title.setObjectName("logoText")
        sub = QLabel("产品库存管理")
        sub.setObjectName("logoSub")
        logo_text.addWidget(title)
        logo_text.addWidget(sub)
        logo.addWidget(logo_icon)
        logo.addLayout(logo_text, 1)
        sv.addLayout(logo)

        sv.addSpacing(22)

        self.nav = QListWidget()
        self.nav.setObjectName("nav")
        self.nav.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sv.addWidget(self.nav, 1)

        # 底部数据小卡片（彩蛋入口：连点 3 次打开小游戏）
        info = ClickableFrame()
        info.setObjectName("sideInfo")
        self.info_frame = info
        self._secret_clicks = []
        info.clicked.connect(self._on_info_clicked)
        iv = QVBoxLayout(info)
        iv.setContentsMargins(14, 12, 14, 12)
        iv.setSpacing(8)

        self.info_products = QLabel("0")
        self.info_products.setObjectName("sideInfoValue")
        self.info_low = QLabel("0")
        self.info_low.setObjectName("sideInfoValue")

        def info_row(text, value_label):
            h = QHBoxLayout()
            h.setSpacing(6)
            label = QLabel(text)
            label.setObjectName("sideInfoLabel")
            h.addWidget(label)
            h.addStretch(1)
            h.addWidget(value_label)
            return h

        iv.addLayout(info_row("产品总数", self.info_products))
        iv.addLayout(info_row("低库存", self.info_low))

        # 让卡片里的文字不拦截鼠标点击，点击能落到卡片本身上
        for child in info.findChildren(QLabel):
            child.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        info_wrap = QHBoxLayout()
        info_wrap.setContentsMargins(14, 0, 14, 0)
        info_wrap.addWidget(info)
        sv.addLayout(info_wrap)

        # ---------- 内容区 ----------
        self.stack = QStackedWidget()
        self.pages = []
        for label, icon, cls in [
            ("产品库存", "📦", ProductPage),
            ("出入库流水", "🧾", RecordPage),
            ("分类管理", "🗂️", CategoryPage),
            ("统计图表", "📊", StatsPage),
        ]:
            page = cls()
            self.pages.append(page)
            self.stack.addWidget(page)
            self.nav.addItem(f"{icon}    {label}")
            if hasattr(page, "dataChanged"):
                page.dataChanged.connect(self.refresh_status)

        self.nav.currentRowChanged.connect(self._on_nav_changed)
        self.nav.setCurrentRow(0)

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(central)

    def _on_nav_changed(self, row):
        if row < 0:
            return
        self.stack.setCurrentIndex(row)
        page = self.pages[row]
        if hasattr(page, "refresh"):
            page.refresh()
        fade_in_widget(page)
        self.refresh_status()

    def refresh_status(self):
        o = get_overview()
        self.info_products.setText(str(o["total_products"]))
        low = o["low_stock"]
        if low:
            self.info_low.setText(f'<span style="color:#dc2626;">{low}</span>')
        else:
            self.info_low.setText("0")

    # ---------- 隐藏彩蛋：连点 3 次打开贪吃蛇 ----------
    def _on_info_clicked(self):
        now = time.monotonic()
        self._secret_clicks = [t for t in self._secret_clicks if now - t < 0.9]
        self._secret_clicks.append(now)
        if len(self._secret_clicks) >= 3:
            self._secret_clicks.clear()
            self._open_snake_game()

    def _open_snake_game(self):
        SnakeGameDialog(self).exec()
