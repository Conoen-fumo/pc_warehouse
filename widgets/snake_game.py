# -*- coding: utf-8 -*-
"""贪吃蛇小游戏（隐藏彩蛋）：连点侧边栏左下角数据卡片 3 次打开。

规则：经典模式 —— 撞墙或撞到自己结束；吃到豆变长、越吃越快；
空格暂停，R 重新开始。豆的样子从程序里已有的表情中随机挑选。
"""
import random
from collections import deque

from PySide6.QtCore import QRectF, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from icons import PRIMARY_ICONS, SUB_ICONS

ACCENT = "#4f46e5"
ACCENT_LIGHT = "#c7d2fe"
TEXT = "#0f172a"
TEXT_2 = "#64748b"

# 豆的表情：直接复用程序里已有的分类图标表情，随机挑选
FOOD_EMOJI = tuple(sorted(set(PRIMARY_ICONS.values()) | set(SUB_ICONS.values())))


class SnakeCanvas(QWidget):
    """游戏画布：负责蛇的移动、吃豆、碰撞与绘制。"""

    scoreChanged = Signal(int)
    gameOver = Signal(int)

    GRID = 20
    CELL = 22

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(self.GRID * self.CELL, self.GRID * self.CELL)
        self.setFocusPolicy(Qt.StrongFocus)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._interval = 150
        self.reset()

    # ---------- 状态 ----------
    def reset(self):
        self._timer.stop()
        mid = self.GRID // 2
        # 蛇头在最前面
        self._snake = deque((mid - i, mid) for i in range(4))
        self._dir = (1, 0)
        self._pending = []
        self._score = 0
        self._paused = False
        self._over = False
        self._food = None
        self._food_char = ""
        self._spawn_food()
        self._update_speed()
        self.scoreChanged.emit(self._score)
        self.update()

    def start(self):
        if self._over:
            self.reset()
        self._paused = False
        self.setFocus()
        self._timer.start(self._interval)
        self.update()

    def stop(self):
        self._timer.stop()

    # ---------- 逻辑 ----------
    def _update_speed(self):
        self._interval = max(70, 150 - self._score * 3)

    def _spawn_food(self):
        occupied = set(self._snake)
        free = [
            (x, y)
            for x in range(self.GRID)
            for y in range(self.GRID)
            if (x, y) not in occupied
        ]
        if not free:
            self._food = None
            return
        self._food = random.choice(free)
        self._food_char = random.choice(FOOD_EMOJI)

    def _tick(self):
        if self._paused or self._over:
            return

        while self._pending:
            nd = self._pending.pop(0)
            if (nd[0] + self._dir[0], nd[1] + self._dir[1]) != (0, 0):
                self._dir = nd
                break

        hx, hy = self._snake[0]
        nx, ny = hx + self._dir[0], hy + self._dir[1]

        # 撞墙
        if not (0 <= nx < self.GRID and 0 <= ny < self.GRID):
            self._finish()
            return

        # 撞到自己（尾巴那一格下一步会空出来，允许进入）
        if (nx, ny) in self._snake and (nx, ny) != self._snake[-1]:
            self._finish()
            return

        self._snake.appendleft((nx, ny))
        if self._food == (nx, ny):
            self._score += 1
            self.scoreChanged.emit(self._score)
            self._update_speed()
            self._timer.setInterval(self._interval)
            self._spawn_food()
        else:
            self._snake.pop()
        self.update()

    def _finish(self):
        self._over = True
        self._timer.stop()
        self.gameOver.emit(self._score)
        self.update()

    # ---------- 键盘 ----------
    def keyPressEvent(self, event):
        key = event.key()
        mapping = {
            Qt.Key_Up: (0, -1),
            Qt.Key_W: (0, -1),
            Qt.Key_Down: (0, 1),
            Qt.Key_S: (0, 1),
            Qt.Key_Left: (-1, 0),
            Qt.Key_A: (-1, 0),
            Qt.Key_Right: (1, 0),
            Qt.Key_D: (1, 0),
        }
        if key in mapping:
            new_dir = mapping[key]
            last = self._pending[-1] if self._pending else self._dir
            if (new_dir[0] + last[0], new_dir[1] + last[1]) != (0, 0):
                if new_dir != last and len(self._pending) < 2:
                    self._pending.append(new_dir)
            return
        if key == Qt.Key_Space:
            if not self._over:
                self._paused = not self._paused
                if self._paused:
                    self._timer.stop()
                else:
                    self._timer.start(self._interval)
                self.update()
            return
        if key == Qt.Key_R:
            self.reset()
            self.start()
            return
        super().keyPressEvent(event)

    # ---------- 绘制 ----------
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#f8fafc"))

        # 细网格
        p.setPen(QPen(QColor("#eef1f6"), 1))
        for i in range(1, self.GRID):
            pos = i * self.CELL
            p.drawLine(pos, 0, pos, self.height())
            p.drawLine(0, pos, self.width(), pos)

        # 豆（随机表情）
        if self._food is not None:
            fx, fy = self._food
            rect = QRectF(fx * self.CELL, fy * self.CELL, self.CELL, self.CELL)
            f = QFont("Segoe UI Emoji")
            f.setPixelSize(int(self.CELL * 0.72))
            p.setFont(f)
            p.drawText(rect, Qt.AlignCenter, self._food_char)

        # 蛇身：从头部深紫渐变到尾部浅紫
        n = len(self._snake)
        head = QColor(ACCENT)
        tail = QColor(ACCENT_LIGHT)
        for i, (x, y) in enumerate(self._snake):
            t = i / max(n - 1, 1)
            c = QColor(
                int(head.red() + (tail.red() - head.red()) * t),
                int(head.green() + (tail.green() - head.green()) * t),
                int(head.blue() + (tail.blue() - head.blue()) * t),
            )
            rect = QRectF(x * self.CELL + 2, y * self.CELL + 2,
                          self.CELL - 4, self.CELL - 4)
            p.setPen(Qt.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(rect, 6, 6)

        # 蛇头眼睛
        hx, hy = self._snake[0]
        cx = hx * self.CELL + self.CELL / 2
        cy = hy * self.CELL + self.CELL / 2
        dx, dy = self._dir
        px, py = -dy, dx  # 垂直于前进方向
        p.setBrush(QColor("#ffffff"))
        for side in (-1, 1):
            ex = cx + dx * 3 + px * 4 * side
            ey = cy + dy * 3 + py * 4 * side
            p.drawEllipse(QRectF(ex - 2, ey - 2, 4, 4))
        p.setBrush(QColor("#0f172a"))
        for side in (-1, 1):
            ex = cx + dx * 3.8 + px * 4 * side
            ey = cy + dy * 3.8 + py * 4 * side
            p.drawEllipse(QRectF(ex - 1, ey - 1, 2, 2))

        # 暂停 / 结束遮罩
        if self._paused or self._over:
            p.fillRect(self.rect(), QColor(255, 255, 255, 235))
            if self._over:
                f = QFont("Microsoft YaHei UI")
                f.setPixelSize(24)
                f.setBold(True)
                p.setFont(f)
                p.setPen(QColor(TEXT))
                p.drawText(self.rect().adjusted(0, -34, 0, -34),
                           Qt.AlignCenter, "游戏结束")
                f2 = QFont("Microsoft YaHei UI")
                f2.setPixelSize(14)
                p.setFont(f2)
                p.setPen(QColor(TEXT_2))
                p.drawText(self.rect().adjusted(0, 30, 0, 30), Qt.AlignCenter,
                           f"得分 {self._score}　·　按 R 重新开始")
            else:
                f = QFont("Microsoft YaHei UI")
                f.setPixelSize(20)
                f.setBold(True)
                p.setFont(f)
                p.setPen(QColor(TEXT))
                p.drawText(self.rect(), Qt.AlignCenter, "已暂停 · 按空格继续")
        p.end()


class SnakeGameDialog(QDialog):
    """游戏窗口：显示分数与最高分，关闭窗口即结束游戏。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("贪吃蛇")
        self.setFixedSize(500, 580)

        self._settings = QSettings("PcWarehouse", "SnakeGame")
        self._best = self._load_best()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 16)
        layout.setSpacing(10)

        header = QHBoxLayout()
        self.score_label = QLabel("分数 0")
        self.score_label.setStyleSheet(
            f"font-size: 18px; font-weight: 700; color: {TEXT};"
        )
        self.best_label = QLabel(f"最高分 {self._best}")
        self.best_label.setStyleSheet(f"font-size: 13px; color: {TEXT_2};")
        header.addWidget(self.score_label)
        header.addStretch(1)
        header.addWidget(self.best_label)
        layout.addLayout(header)

        self.canvas = SnakeCanvas(self)
        self.canvas.scoreChanged.connect(self._on_score)
        self.canvas.gameOver.connect(self._on_game_over)
        layout.addWidget(self.canvas, 0, Qt.AlignHCenter)

        hint = QLabel("方向键 / WASD 移动　·　空格 暂停　·　R 重新开始　·　Esc 关闭")
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: #94a3b8; font-size: 12px;")
        layout.addWidget(hint)

    # ---------- 最高分 ----------
    def _load_best(self) -> int:
        try:
            return int(self._settings.value("high_score", 0) or 0)
        except (TypeError, ValueError):
            return 0

    def _save_best(self, score):
        if score > self._best:
            self._best = score
            self._settings.setValue("high_score", score)
            self.best_label.setText(f"最高分 {self._best}")

    # ---------- 事件 ----------
    def _on_score(self, score):
        self.score_label.setText(f"分数 {score}")

    def _on_game_over(self, score):
        self._save_best(score)

    def showEvent(self, event):
        super().showEvent(event)
        self.canvas.setFocus()
        self.canvas.start()

    def closeEvent(self, event):
        self.canvas.stop()
        super().closeEvent(event)
