# -*- coding: utf-8 -*-
"""界面动画工具：按钮回弹、淡入、数字滚动、表格逐行填充。"""
from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QTimer, QVariantAnimation
from PySide6.QtWidgets import QGraphicsOpacityEffect, QPushButton


class AnimatedButton(QPushButton):
    """按下时文字轻微下沉、松开回弹的按钮。"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(130)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(self._apply_press)

    def _apply_press(self, v):
        offset = max(0, int(round(float(v) * 2)))
        # 只覆盖内边距，其余样式继续沿用全局样式表
        self.setStyleSheet(
            f"padding-top: {8 + offset}px; padding-bottom: {max(8 - offset, 6)}px;"
        )

    def _animate_to(self, value):
        self._anim.stop()
        self._anim.setStartValue(self._anim.currentValue() or 0.0)
        self._anim.setEndValue(float(value))
        self._anim.start()

    def mousePressEvent(self, event):
        self._animate_to(1.0)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self._animate_to(0.0)
        super().mouseReleaseEvent(event)


def fade_in_widget(widget, duration=180):
    """让一个控件淡入出现；结束后移除效果，避免影响后续绘制和性能。"""
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.OutCubic)

    def _finished():
        try:
            widget.setGraphicsEffect(None)
        except RuntimeError:
            pass

    anim.finished.connect(_finished)
    widget._fade_anim = anim  # 持有引用，防止被垃圾回收
    anim.start()
    return anim


def fade_in_window(widget, duration=160):
    """让一个窗口（如弹窗）淡入出现。"""
    widget.setWindowOpacity(0.0)
    anim = QPropertyAnimation(widget, b"windowOpacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    widget._fade_anim = anim
    anim.start()
    return anim


def count_up(label, target, formatter=str, duration=650):
    """让标签里的数字从 0 滚动增长到目标值。"""
    old = getattr(label, "_count_anim", None)
    if old is not None:
        old.stop()
    anim = QVariantAnimation(label)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(float(target))
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.valueChanged.connect(lambda v: label.setText(formatter(v)))
    label._count_anim = anim
    anim.start()
    return anim


class TableFiller:
    """让表格逐行出现；行数很多时一次性填充，避免卡顿。"""

    def __init__(self, table, total, fill_row, interval=12, max_stagger=40):
        self.table = table
        self.total = total
        self.fill_row = fill_row
        self.interval = interval
        self.max_stagger = max_stagger
        self._i = 0
        self._timer = QTimer(table)
        self._timer.timeout.connect(self._tick)

    def start(self):
        self._timer.stop()
        self.table.setRowCount(0)
        if self.total <= 0:
            return
        if self.total > self.max_stagger:
            for i in range(self.total):
                self.table.insertRow(i)
                self.fill_row(i)
            return
        self._i = 0
        self._timer.start(self.interval)

    def _tick(self):
        if self._i >= self.total:
            self._timer.stop()
            return
        self.table.insertRow(self._i)
        self.fill_row(self._i)
        self._i += 1
        if self._i >= self.total:
            self._timer.stop()

    def stop(self):
        self._timer.stop()
