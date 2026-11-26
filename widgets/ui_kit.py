# -*- coding: utf-8 -*-
"""现代风格界面的通用零件：配色、卡片、无网格线表格委托。"""
from PySide6.QtCore import QEvent, QModelIndex, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPalette
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QFrame, QGraphicsDropShadowEffect,
    QStyle, QStyleOptionViewItem, QStyledItemDelegate, QTableView, QTableWidget,
)

try:
    import shiboken6
except ImportError:  # 理论上 PySide6 一定带，保底而已
    shiboken6 = None


def _is_alive(obj) -> bool:
    if obj is None:
        return False
    if shiboken6 is None:
        return True
    try:
        return shiboken6.isValid(obj)
    except Exception:
        return False

# ---------- 设计变量 ----------
BG = "#f5f6fa"
SURFACE = "#ffffff"
BORDER = "#eceef4"
TEXT = "#0f172a"
TEXT_2 = "#64748b"
TEXT_3 = "#94a3b8"
ACCENT = "#4f46e5"
ACCENT_HOVER = "#4338ca"
ACCENT_SOFT = "#eef2ff"
SUCCESS = "#059669"
SUCCESS_SOFT = "#ecfdf5"
DANGER = "#dc2626"
DANGER_SOFT = "#fef2f2"
WARN = "#d97706"

ROW_HOVER = "#f8fafc"
ROW_HEIGHT = 46
HEADER_HEIGHT = 42


def add_soft_shadow(widget, blur=20, dy=4, alpha=16):
    """给控件加一层很淡的投影，营造卡片悬浮感。"""
    eff = QGraphicsDropShadowEffect(widget)
    eff.setBlurRadius(blur)
    eff.setOffset(0, dy)
    eff.setColor(QColor(15, 23, 42, alpha))
    widget.setGraphicsEffect(eff)
    return eff


def _row_path(rect: QRectF, radius: float, left: bool, right: bool) -> QPainterPath:
    """一行中某一格背景的路径：整行左端圆角、右端圆角，中间无缝衔接。"""
    path = QPainterPath()
    l, t, r, b = rect.left(), rect.top(), rect.right(), rect.bottom()
    rad = min(radius, rect.height() / 2)

    if left:
        path.moveTo(l + rad, t)
    else:
        path.moveTo(l, t)
    if right:
        path.lineTo(r - rad, t)
        path.arcTo(QRectF(r - 2 * rad, t, 2 * rad, 2 * rad), 90, -90)
        path.lineTo(r, b - rad)
        path.arcTo(QRectF(r - 2 * rad, b - 2 * rad, 2 * rad, 2 * rad), 0, -90)
    else:
        path.lineTo(r, t)
        path.lineTo(r, b)
    if left:
        path.lineTo(l + rad, b)
        path.arcTo(QRectF(l, b - 2 * rad, 2 * rad, 2 * rad), 270, -90)
        path.lineTo(l, t + rad)
        path.arcTo(QRectF(l, t, 2 * rad, 2 * rad), 180, -90)
    else:
        path.lineTo(l, b)
    path.closeSubpath()
    return path


class ModernTable(QTableWidget):
    """不使用 Qt 自带的选中机制：自己记住选中行。

    Qt 会给"当前格"画一条黑色/灰色装饰线（右侧和下方），清掉当前格又会连带清掉选中，
    所以干脆关闭 Qt 选中，用 _selected_row 自己管理高亮。
    """

    rowClicked = Signal(int)  # 点击的行号；-1 表示点到了空白处

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._selected_row = -1
        self.setSelectionMode(QAbstractItemView.NoSelection)

    def selected_row(self) -> int:
        return self._selected_row

    def clear_selection(self):
        self._selected_row = -1
        self.viewport().update()

    def _set_row(self, row):
        if row != self._selected_row:
            self._selected_row = row
            self.viewport().update()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        idx = self.indexAt(event.position().toPoint())
        row = idx.row() if idx.isValid() else -1
        # 立刻清掉"当前格"，避免 Qt 绘制装饰线
        self.setCurrentIndex(QModelIndex())
        self._set_row(row)
        self.rowClicked.emit(row)

    def keyPressEvent(self, event):
        super().keyPressEvent(event)
        self.setCurrentIndex(QModelIndex())


class ModernTableDelegate(QStyledItemDelegate):
    """现代表格行：无网格线、鼠标悬停浅色高亮、选中是圆角浅紫块。"""

    def __init__(self, view, radius=10, pad_x=12):
        super().__init__(view)
        self._view = view
        self._radius = radius
        self._pad_x = pad_x
        self._hover_row = -1
        view.setMouseTracking(True)
        view.viewport().setMouseTracking(True)
        view.viewport().installEventFilter(self)

    def eventFilter(self, obj, event):
        # 窗口销毁过程中事件可能还会进来，此时控件已失效，直接跳过
        if not _is_alive(self._view):
            return False
        if obj is self._view.viewport():
            if event.type() == QEvent.Leave:
                if self._hover_row != -1:
                    self._hover_row = -1
                    self._view.viewport().update()
            elif event.type() == QEvent.MouseMove:
                idx = self._view.indexAt(event.position().toPoint())
                row = idx.row() if idx.isValid() else -1
                if row != self._hover_row:
                    self._hover_row = row
                    self._view.viewport().update()
        return super().eventFilter(obj, event)

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)

        # 先整格铺一层底色，盖住 Qt 画在单元格底层的选中/焦点黑框
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(SURFACE))
        painter.drawRect(opt.rect)

        row_rect = QRectF(opt.rect.adjusted(0, 2, 0, -2))
        sel_row = -1
        if hasattr(self._view, "selected_row"):
            sel_row = self._view.selected_row()
        selected = (index.row() == sel_row) or bool(opt.state & QStyle.State_Selected)
        hovered = index.row() == self._hover_row

        bg = None
        if selected:
            bg = QColor(ACCENT_SOFT)
        elif opt.backgroundBrush.style() != Qt.NoBrush:
            bg = opt.backgroundBrush.color()
        elif hovered:
            bg = QColor(ROW_HOVER)

        if bg is not None and bg.isValid():
            try:
                last_col = self._view.model().columnCount() - 1
            except AttributeError:
                last_col = 0
            path = _row_path(
                row_rect, self._radius,
                left=index.column() == 0,
                right=index.column() == last_col,
            )
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(bg))
            painter.drawPath(path)

        opt.state &= ~(
            QStyle.State_Selected | QStyle.State_MouseOver | QStyle.State_HasFocus
        )
        opt.backgroundBrush = QBrush(Qt.NoBrush)
        opt.rect = opt.rect.adjusted(self._pad_x, 0, -self._pad_x, 0)
        style = opt.widget.style() if opt.widget else QApplication.style()
        style.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        painter.restore()


class _PopupItemDelegate(QStyledItemDelegate):
    """下拉弹层的列表项：浅紫圆角高亮，不画焦点边框。"""

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)

        rect = QRectF(opt.rect.adjusted(5, 2, -5, -2))
        selected = bool(opt.state & QStyle.State_Selected)
        hovered = bool(opt.state & QStyle.State_MouseOver)
        if selected or hovered:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(ACCENT_SOFT if selected else ROW_HOVER))
            painter.drawRoundedRect(rect, 7, 7)

        opt.state &= ~(
            QStyle.State_Selected | QStyle.State_MouseOver | QStyle.State_HasFocus
        )
        opt.backgroundBrush = QBrush(Qt.NoBrush)
        opt.rect = opt.rect.adjusted(11, 0, -11, 0)
        style = opt.widget.style() if opt.widget else QApplication.style()
        style.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        painter.restore()

    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        size.setHeight(max(size.height(), 34))
        return size


POPUP_VIEW_QSS = "QListView { border: none; background: #ffffff; outline: 0px; }"
POPUP_CONTAINER_QSS = (
    "QFrame { border: 1px solid #e6e9f0; border-radius: 10px; background: #ffffff; }"
    " QComboBoxPrivateScroller { background: #ffffff; border: none; }"
)


class ModernCombo(QComboBox):
    """现代下拉框：弹层是独立窗口，主窗口样式传不到，需要单独设置外观。"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        view = self.view()
        view.setFrameShape(QFrame.NoFrame)
        view.setStyleSheet(POPUP_VIEW_QSS)
        view.setMouseTracking(True)
        view.setItemDelegate(_PopupItemDelegate(view))
        pal = view.palette()
        pal.setColor(QPalette.Highlight, QColor(ACCENT_SOFT))
        pal.setColor(QPalette.HighlightedText, QColor(ACCENT))
        view.setPalette(pal)

    def showPopup(self):
        super().showPopup()
        view = self.view()
        win = view.window()
        if win is not None and win is not self:
            win.setStyleSheet(POPUP_CONTAINER_QSS)
            # 内容几乎不需要滚动时，隐藏底部那个多余的小箭头
            try:
                if view.verticalScrollBar().maximum() <= 2:
                    for child in win.children():
                        if child.metaObject().className() == "QComboBoxPrivateScroller":
                            child.hide()
            except Exception:
                pass
            win.update()


def setup_table(table: QTableView, pad_x=12):
    """把普通表格变成现代风格表格（无网格线、行高、悬停、圆角选中）。"""
    table.setShowGrid(False)
    table.setFrameShape(QFrame.NoFrame)
    table.setAlternatingRowColors(False)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.NoSelection)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setFocusPolicy(Qt.NoFocus)
    table.setWordWrap(False)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(ROW_HEIGHT)
    table.horizontalHeader().setHighlightSections(False)
    table.horizontalHeader().setFixedHeight(HEADER_HEIGHT)
    table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    table.setItemDelegate(ModernTableDelegate(table, pad_x=pad_x))
    return table
