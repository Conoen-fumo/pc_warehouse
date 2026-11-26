# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTableWidgetItem, QHeaderView, QFrame,
)
from PySide6.QtGui import QColor

import database as db
from utils import fmt_qty
from export import export_to_excel
from widgets.anim import AnimatedButton, TableFiller
from widgets.ui_kit import ModernCombo, ModernTable, setup_table


TYPE_TEXT = {"in": "入库", "out": "出库", "adjust": "调整"}
TYPE_COLOR = {"in": "#059669", "out": "#dc2626", "adjust": "#d97706"}


class RecordPage(QWidget):
    def __init__(self):
        super().__init__()
        self._filler = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(16)

        header = QHBoxLayout()
        header.setSpacing(10)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        title = QLabel("出入库流水")
        title.setObjectName("pageTitle")
        self.subtitle = QLabel("共 0 条记录")
        self.subtitle.setObjectName("pageSub")
        titles.addWidget(title)
        titles.addWidget(self.subtitle)
        header.addLayout(titles)
        header.addStretch(1)

        self.btn_export = AnimatedButton("导出 Excel")
        self.btn_export.setObjectName("ghost")
        self.btn_export.clicked.connect(self._export)
        header.addWidget(self.btn_export)
        layout.addLayout(header)

        # 筛选卡片
        filter_card = QFrame()
        filter_card.setObjectName("card")
        fl = QHBoxLayout(filter_card)
        fl.setContentsMargins(16, 12, 16, 12)
        fl.setSpacing(10)

        self.type_combo = ModernCombo()
        self.type_combo.setMinimumWidth(130)
        self.type_combo.addItem("全部类型", None)
        for k, v in TYPE_TEXT.items():
            self.type_combo.addItem(v, k)
        self.type_combo.currentIndexChanged.connect(self.refresh)
        fl.addWidget(self.type_combo)

        self.search = QLineEdit()
        self.search.setClearButtonEnabled(True)
        self.search.setPlaceholderText("🔍  按产品名称搜索")
        self.search.textChanged.connect(self.refresh)
        fl.addWidget(self.search, 1)
        layout.addWidget(filter_card)

        # 表格卡片
        table_card = QFrame()
        table_card.setObjectName("card")
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(14, 12, 14, 12)
        tl.setSpacing(6)

        self.table = ModernTable(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["时间", "产品", "类型", "数量", "变动前", "变动后", "备注"]
        )
        setup_table(self.table)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(QHeaderView.Interactive)
        for col, w in [(0, 150), (1, 190), (2, 80), (3, 90), (4, 90), (5, 90)]:
            self.table.setColumnWidth(col, w)
        h.setSectionResizeMode(6, QHeaderView.Stretch)
        tl.addWidget(self.table, 1)
        layout.addWidget(table_card, 1)

    def _rows(self):
        typ = self.type_combo.currentData()
        keyword = self.search.text().strip()
        rows = db.get_transactions(limit=1000)
        if typ:
            rows = [r for r in rows if r["type"] == typ]
        if keyword:
            rows = [r for r in rows if keyword in (r["product_name"] or "")]
        return rows

    def refresh(self):
        rows = self._rows()
        self.subtitle.setText(f"共 {len(rows)} 条记录")
        self.table.clear_selection()
        if self._filler is not None:
            self._filler.stop()
        self._filler = TableFiller(
            self.table, len(rows), lambda i: self._fill_row(i, rows[i])
        )
        self._filler.start()

    def _fill_row(self, i, r):
        self.table.setItem(i, 0, QTableWidgetItem(r["created_at"] or ""))
        self.table.setItem(i, 1, QTableWidgetItem(r["product_name"] or "（已删除）"))
        t = QTableWidgetItem(TYPE_TEXT.get(r["type"], r["type"]))
        t.setForeground(QColor(TYPE_COLOR.get(r["type"], "#334155")))
        self.table.setItem(i, 2, t)

        q = QTableWidgetItem(fmt_qty(r["quantity"]))
        q.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.table.setItem(i, 3, q)
        b = QTableWidgetItem(fmt_qty(r["stock_before"]))
        b.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.table.setItem(i, 4, b)
        a = QTableWidgetItem(fmt_qty(r["stock_after"]))
        a.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.table.setItem(i, 5, a)
        self.table.setItem(i, 6, QTableWidgetItem(r["note"] or ""))

    def _export(self):
        rows = self._rows()
        data = [
            [r["created_at"], r["product_name"] or "（已删除）",
             TYPE_TEXT.get(r["type"], r["type"]), r["quantity"],
             r["stock_before"], r["stock_after"], r["note"]]
            for r in rows
        ]
        export_to_excel(
            ["时间", "产品", "类型", "数量", "变动前", "变动后", "备注"],
            data, "出入库流水.xlsx", self,
        )
