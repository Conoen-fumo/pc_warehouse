# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt, QMargins
from PySide6.QtGui import QColor, QPainter, QBrush
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTableWidgetItem, QHeaderView,
)
from PySide6.QtCharts import (
    QChart, QChartView, QBarSet, QHorizontalBarSeries, QBarCategoryAxis,
    QValueAxis, QPieSeries, QAbstractBarSeries, QLegend,
)

import database as db
from utils import fmt_qty
from export import export_to_excel
from widgets.anim import AnimatedButton, TableFiller, count_up
from widgets.ui_kit import ModernTable, setup_table, TEXT_2, ACCENT


# 现代分类色板
CAT_COLORS = [
    "#4f46e5", "#06b6d4", "#10b981", "#f59e0b",
    "#ef4444", "#8b5cf6", "#ec4899", "#14b8a6",
]


class StatCard(QFrame):
    def __init__(self, icon, title, tint_bg):
        super().__init__()
        self.setObjectName("statCard")
        self.setMinimumHeight(96)
        h = QHBoxLayout(self)
        h.setContentsMargins(18, 16, 18, 16)
        h.setSpacing(14)

        chip = QLabel(icon)
        chip.setAlignment(Qt.AlignCenter)
        chip.setFixedSize(44, 44)
        chip.setStyleSheet(
            f"background: {tint_bg}; border-radius: 12px; font-size: 20px;"
        )
        h.addWidget(chip)

        v = QVBoxLayout()
        v.setSpacing(0)
        t = QLabel(title)
        t.setObjectName("cardLabel")
        self.value = QLabel("0")
        self.value.setObjectName("cardValue")
        v.addWidget(t)
        v.addWidget(self.value)
        h.addLayout(v, 1)


class StatsPage(QWidget):
    def __init__(self):
        super().__init__()
        self._filler = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(16)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        title = QLabel("统计图表")
        title.setObjectName("pageTitle")
        sub = QLabel("库存分布一览，低库存一眼可见")
        sub.setObjectName("pageSub")
        titles.addWidget(title)
        titles.addWidget(sub)
        layout.addLayout(titles)

        # 概览卡片
        cards = QHBoxLayout()
        cards.setSpacing(16)
        self.card_products = StatCard("📦", "产品总数", "#eef2ff")
        self.card_stock = StatCard("🧮", "库存总数量", "#ecfdf5")
        self.card_low = StatCard("⚠️", "低库存产品", "#fef2f2")
        for c in (self.card_products, self.card_stock, self.card_low):
            cards.addWidget(c, 1)
        layout.addLayout(cards)

        # 图表卡片
        charts = QHBoxLayout()
        charts.setSpacing(16)

        bar_card, bar_body = self._make_card("各大类库存数量")
        self.bar_view = QChartView()
        self._style_chart_view(self.bar_view)
        bar_body.addWidget(self.bar_view, 1)
        charts.addWidget(bar_card, 1)

        pie_card, pie_body = self._make_card("各大类产品数量占比")
        self.pie_view = QChartView()
        self._style_chart_view(self.pie_view)
        pie_body.addWidget(self.pie_view, 1)
        charts.addWidget(pie_card, 1)

        layout.addLayout(charts, 1)

        # 低库存卡片
        low_card, low_body = self._make_card("低库存产品")
        self.btn_export = AnimatedButton("导出 Excel")
        self.btn_export.setObjectName("ghost")
        self.btn_export.clicked.connect(self._export)
        low_body.addWidget(self.btn_export, alignment=Qt.AlignRight)

        self.low_table = ModernTable(0, 5)
        self.low_table.setHorizontalHeaderLabels(
            ["产品名称", "分类", "单位", "当前库存", "最低库存"]
        )
        setup_table(self.low_table)
        h = self.low_table.horizontalHeader()
        h.setSectionResizeMode(QHeaderView.Interactive)
        self.low_table.setColumnWidth(0, 200)
        self.low_table.setColumnWidth(1, 180)
        self.low_table.setColumnWidth(2, 70)
        self.low_table.setColumnWidth(3, 100)
        h.setSectionResizeMode(4, QHeaderView.Stretch)
        self.low_table.setMinimumHeight(140)
        low_body.addWidget(self.low_table, 1)
        layout.addWidget(low_card, 1)

    @staticmethod
    def _make_card(title_text):
        card = QFrame()
        card.setObjectName("card")
        body = QVBoxLayout(card)
        body.setContentsMargins(16, 14, 16, 12)
        body.setSpacing(8)
        title = QLabel(title_text)
        title.setObjectName("sectionTitle")
        body.addWidget(title)
        return card, body

    @staticmethod
    def _style_chart_view(view):
        view.setStyleSheet("background: transparent; border: none;")
        view.setBackgroundBrush(QBrush(Qt.transparent))
        view.setRenderHint(QPainter.Antialiasing)
        view.setMinimumHeight(220)

    def _chart_entries(self):
        """按一级大类聚合，过滤掉没有产品的大类。"""
        entries = []
        for r in db.get_stats_by_primary():
            if r["product_count"] <= 0:
                continue
            pid = r["primary_id"]
            color = CAT_COLORS[(pid - 1) % len(CAT_COLORS)]
            entries.append({
                "name": r["primary_name"],
                "color": color,
                "count": r["product_count"],
                "stock": r["total_stock"],
            })
        unc = db.count_uncategorized()
        if unc["count"] > 0:
            entries.append({
                "name": "未分类", "color": "#94a3b8",
                "count": unc["count"], "stock": unc["stock"],
            })
        return entries

    def refresh(self):
        o = db.get_overview()
        count_up(self.card_products.value, o["total_products"], lambda v: str(int(round(v))))
        count_up(self.card_stock.value, o["total_stock"], lambda v: fmt_qty(v))
        count_up(self.card_low.value, o["low_stock"], lambda v: str(int(round(v))))
        self._draw_bar()
        self._draw_pie()
        self._load_low_table()

    def _new_chart(self):
        chart = QChart()
        chart.setBackgroundBrush(QBrush(Qt.transparent))
        chart.setBackgroundRoundness(0)
        chart.setPlotAreaBackgroundVisible(False)
        chart.setMargins(QMargins(6, 6, 6, 6))
        chart.setAnimationOptions(QChart.SeriesAnimations)
        chart.setAnimationDuration(650)
        chart.legend().setLabelColor(QColor(TEXT_2))
        return chart

    def _draw_bar(self):
        entries = self._chart_entries()
        chart = self._new_chart()
        chart.legend().setVisible(False)

        if not entries:
            self.bar_view.setChart(chart)
            return

        bar_set = QBarSet("库存数量")
        for e in entries:
            bar_set.append(e["stock"])
        bar_set.setColor(QColor(ACCENT))
        try:
            bar_set.setLabelColor(QColor(TEXT_2))
        except AttributeError:
            pass

        series = QHorizontalBarSeries()
        series.append(bar_set)
        series.setLabelsVisible(True)
        series.setLabelsPosition(QAbstractBarSeries.LabelsOutsideEnd)
        chart.addSeries(series)

        axis_y = QBarCategoryAxis()
        axis_y.append([e["name"] for e in entries])
        axis_y.setLabelsColor(QColor(TEXT_2))
        axis_y.setLineVisible(False)
        chart.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)

        max_v = max((e["stock"] for e in entries), default=0)
        axis_x = QValueAxis()
        axis_x.setRange(0, max_v * 1.15 if max_v > 0 else 1)
        axis_x.applyNiceNumbers()
        axis_x.setLabelFormat("%g")
        axis_x.setLabelsColor(QColor(TEXT_2))
        axis_x.setGridLineColor(QColor("#eef1f6"))
        axis_x.setLineVisible(False)
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)

        self.bar_view.setChart(chart)

    def _draw_pie(self):
        entries = self._chart_entries()
        total = sum(e["count"] for e in entries)
        chart = self._new_chart()

        if not entries or total <= 0:
            chart.legend().setVisible(False)
            self.pie_view.setChart(chart)
            return

        series = QPieSeries()
        series.setHoleSize(0.55)
        for e in entries:
            sl = series.append(e["name"], e["count"])
            sl.setColor(QColor(e["color"]))
            sl.setBorderColor(QColor("#ffffff"))
            sl.setBorderWidth(2)
            pct = e["count"] / total * 100
            sl.setLabel(f"{pct:.0f}%")
            sl.setLabelVisible(pct >= 6)
            sl.setLabelBrush(QBrush(QColor(TEXT_2)))
        chart.addSeries(series)
        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignRight)
        try:
            chart.legend().setMarkerShape(QLegend.MarkerShape.Rectangle)
        except AttributeError:
            pass
        self.pie_view.setChart(chart)

    def _load_low_table(self):
        rows = db.get_products(only_low_stock=True)
        self.low_table.clear_selection()
        if self._filler is not None:
            self._filler.stop()
        self._filler = TableFiller(
            self.low_table, len(rows), lambda i: self._fill_low_row(i, rows[i])
        )
        self._filler.start()

    def _fill_low_row(self, i, r):
        self.low_table.setItem(i, 0, QTableWidgetItem(r["name"]))
        cat = f"{r['primary_name'] or ''} / {r['category_name'] or ''}".strip(" /")
        self.low_table.setItem(i, 1, QTableWidgetItem(cat or "未分类"))
        self.low_table.setItem(i, 2, QTableWidgetItem(r["unit"] or "个"))

        s = QTableWidgetItem(fmt_qty(r["stock"]))
        s.setForeground(QColor("#dc2626"))
        s.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.low_table.setItem(i, 3, s)

        m = QTableWidgetItem(fmt_qty(r["min_stock"]))
        m.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.low_table.setItem(i, 4, m)

    def _export(self):
        rows = db.get_products(only_low_stock=True)
        data = [
            [r["name"], f"{r['primary_name'] or ''}/{r['category_name'] or ''}".strip("/"),
             r["unit"] or "个", r["stock"], r["min_stock"]]
            for r in rows
        ]
        export_to_excel(
            ["产品名称", "分类", "单位", "当前库存", "最低库存"],
            data, "低库存产品.xlsx", self,
        )
