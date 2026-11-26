# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QCheckBox, QTableWidgetItem, QHeaderView, QFrame,
    QMessageBox, QDialog, QFormLayout, QDoubleSpinBox, QDialogButtonBox,
)

from PySide6.QtGui import QColor

import database as db
from icons import icon_for
from utils import fmt_qty
from export import export_to_excel
from widgets.anim import AnimatedButton, TableFiller, fade_in_window
from widgets.ui_kit import ModernCombo, ModernTable, setup_table

LOW_BG = "#fef2f2"
LOW_BG_PULSE = "#fde2e2"


class ProductPage(QWidget):
    dataChanged = Signal()

    def __init__(self):
        super().__init__()
        self._last_rows = []
        self._filler = None
        self._low_rows = []
        self._pulse_on = False
        self._build_ui()
        self._pulse_timer = QTimer(self)
        self._pulse_timer.setInterval(1100)
        self._pulse_timer.timeout.connect(self._pulse)
        self._pulse_timer.start()
        self.refresh()

    # ---------- 界面 ----------
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(16)

        # 标题 + 主操作
        header = QHBoxLayout()
        header.setSpacing(10)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        title = QLabel("产品库存")
        title.setObjectName("pageTitle")
        self.subtitle = QLabel("共 0 个产品")
        self.subtitle.setObjectName("pageSub")
        titles.addWidget(title)
        titles.addWidget(self.subtitle)
        header.addLayout(titles)
        header.addStretch(1)

        self.btn_export = AnimatedButton("导出 Excel")
        self.btn_export.setObjectName("ghost")
        self.btn_export.clicked.connect(self._export)
        self.btn_add = AnimatedButton("＋ 新增产品")
        self.btn_add.setObjectName("primary")
        self.btn_add.clicked.connect(self._add)
        header.addWidget(self.btn_export)
        header.addWidget(self.btn_add)
        layout.addLayout(header)

        # 筛选卡片
        filter_card = QFrame()
        filter_card.setObjectName("card")
        fl = QHBoxLayout(filter_card)
        fl.setContentsMargins(16, 12, 16, 12)
        fl.setSpacing(10)

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  搜索名称 / 型号 / 备注")
        self.search.setClearButtonEnabled(True)
        self.search.returnPressed.connect(self._load_table)
        fl.addWidget(self.search, 1)

        self.primary_combo = ModernCombo()
        self.primary_combo.setMinimumWidth(150)
        self.primary_combo.currentIndexChanged.connect(self._on_primary_changed)
        fl.addWidget(self.primary_combo)

        self.secondary_combo = ModernCombo()
        self.secondary_combo.setMinimumWidth(150)
        self.secondary_combo.currentIndexChanged.connect(self._load_table)
        fl.addWidget(self.secondary_combo)

        self.low_only = QCheckBox("只看低库存")
        self.low_only.stateChanged.connect(self._load_table)
        fl.addWidget(self.low_only)
        layout.addWidget(filter_card)

        # 列表卡片
        table_card = QFrame()
        table_card.setObjectName("card")
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(14, 10, 14, 12)
        tl.setSpacing(6)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(4)
        actions = [
            ("↓ 入库", lambda: self._stock("in"), "success"),
            ("↑ 出库", lambda: self._stock("out"), "danger"),
            ("调整库存", lambda: self._stock("adjust"), "ghost"),
            ("编辑", self._edit, "ghost"),
            ("删除", self._delete, "danger"),
        ]
        for text, slot, objname in actions:
            b = AnimatedButton(text)
            b.setObjectName(objname)
            b.clicked.connect(slot)
            toolbar.addWidget(b)
        toolbar.addStretch(1)
        tl.addLayout(toolbar)

        self.table = ModernTable(0, 9)
        self.table.setHorizontalHeaderLabels(
            ["产品名称", "型号", "一级分类", "二级分类", "单位", "当前库存", "最低库存", "状态", "备注"]
        )
        setup_table(self.table)
        self.table.doubleClicked.connect(self._edit)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(QHeaderView.Interactive)
        for col, w in [(0, 170), (1, 120), (2, 100), (3, 110), (4, 60), (5, 90), (6, 90), (7, 110)]:
            self.table.setColumnWidth(col, w)
        h.setSectionResizeMode(8, QHeaderView.Stretch)
        tl.addWidget(self.table, 1)
        layout.addWidget(table_card, 1)

    # ---------- 分类下拉 ----------
    def _reload_primary(self, select_id=None):
        self.primary_combo.blockSignals(True)
        self.primary_combo.clear()
        self.primary_combo.addItem("全部分类", None)
        for c in db.get_primary_categories():
            self.primary_combo.addItem(f"{icon_for(c['name'], True)} {c['name']}", c["id"])
        idx = self.primary_combo.findData(select_id)
        self.primary_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.primary_combo.blockSignals(False)
        self._reload_secondary()

    def _reload_secondary(self):
        pid = self.primary_combo.currentData()
        self.secondary_combo.blockSignals(True)
        self.secondary_combo.clear()
        self.secondary_combo.addItem("全部小类", None)
        for c in db.get_secondary_categories(pid):
            self.secondary_combo.addItem(f"{icon_for(c['name'], False)} {c['name']}", c["id"])
        self.secondary_combo.setCurrentIndex(0)
        self.secondary_combo.blockSignals(False)

    def _on_primary_changed(self):
        self._reload_secondary()
        self._load_table()

    # ---------- 数据加载 ----------
    def refresh(self):
        sel_p = self.primary_combo.currentData()
        sel_s = self.secondary_combo.currentData()
        self._reload_primary(select_id=sel_p)
        self.secondary_combo.blockSignals(True)
        idx_s = self.secondary_combo.findData(sel_s)
        self.secondary_combo.setCurrentIndex(idx_s if idx_s >= 0 else 0)
        self.secondary_combo.blockSignals(False)
        self._load_table()

    def _load_table(self):
        search = self.search.text().strip()
        cat_id = self.secondary_combo.currentData()
        low = self.low_only.isChecked()
        rows = db.get_products(search=search, category_id=cat_id, only_low_stock=low)
        self._last_rows = rows
        self.subtitle.setText(f"共 {len(rows)} 个产品")
        self.table.clear_selection()
        self._low_rows = []
        if self._filler is not None:
            self._filler.stop()
        self._filler = TableFiller(
            self.table, len(rows), lambda i: self._fill_row(i, rows[i])
        )
        self._filler.start()

    def _fill_row(self, i, r):
        name_item = QTableWidgetItem(r["name"])
        name_item.setData(Qt.UserRole, r["id"])
        self.table.setItem(i, 0, name_item)
        self.table.setItem(i, 1, QTableWidgetItem(r["model"] or ""))
        self.table.setItem(i, 2, QTableWidgetItem(r["primary_name"] or "未分类"))
        self.table.setItem(i, 3, QTableWidgetItem(r["category_name"] or "未分类"))
        self.table.setItem(i, 4, QTableWidgetItem(r["unit"] or "个"))

        stock_item = QTableWidgetItem(fmt_qty(r["stock"]))
        stock_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.table.setItem(i, 5, stock_item)

        min_item = QTableWidgetItem(fmt_qty(r["min_stock"]))
        min_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.table.setItem(i, 6, min_item)

        is_low = r["min_stock"] > 0 and r["stock"] <= r["min_stock"]
        status_item = QTableWidgetItem("⚠ 低库存" if is_low else "正常")
        status_item.setForeground(QColor("#dc2626") if is_low else QColor("#059669"))
        self.table.setItem(i, 7, status_item)
        self.table.setItem(i, 8, QTableWidgetItem(r["note"] or ""))

        if is_low:
            self._low_rows.append(i)
            self._paint_low_row(i)

    def _paint_low_row(self, i):
        color = QColor(LOW_BG_PULSE if self._pulse_on else LOW_BG)
        for col in range(self.table.columnCount()):
            cell = self.table.item(i, col)
            if cell is not None:
                cell.setBackground(color)

    def _pulse(self):
        if not self._low_rows:
            return
        self._pulse_on = not self._pulse_on
        for i in self._low_rows:
            self._paint_low_row(i)

    # ---------- 操作 ----------
    def _selected_id(self):
        row = self.table.selected_row()
        if row < 0 or row >= self.table.rowCount():
            return None
        it = self.table.item(row, 0)
        return it.data(Qt.UserRole) if it else None

    def _add(self):
        dlg = ProductDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            d = dlg.data()
            db.add_product(d["name"], d["category_id"], d["unit"], d["model"],
                           d["stock"], d["min_stock"], d["note"])
            self.dataChanged.emit()
            self.refresh()

    def _edit(self):
        pid = self._selected_id()
        if pid is None:
            QMessageBox.information(self, "提示", "请先在列表里选中一个产品。")
            return
        p = db.get_product(pid)
        dlg = ProductDialog(parent=self, product=p)
        if dlg.exec() == QDialog.Accepted:
            d = dlg.data()
            db.update_product(pid, d["name"], d["category_id"], d["unit"],
                              d["model"], d["min_stock"], d["note"])
            self.dataChanged.emit()
            self.refresh()

    def _delete(self):
        pid = self._selected_id()
        if pid is None:
            QMessageBox.information(self, "提示", "请先选中一个产品。")
            return
        p = db.get_product(pid)
        ret = QMessageBox.question(
            self, "确认删除", f"确定删除产品「{p['name']}」吗？\n删除后无法恢复。"
        )
        if ret == QMessageBox.Yes:
            db.delete_product(pid)
            self.dataChanged.emit()
            self.refresh()

    def _stock(self, mode):
        pid = self._selected_id()
        if pid is None:
            QMessageBox.information(self, "提示", "请先选中一个产品。")
            return
        p = db.get_product(pid)
        dlg = StockDialog(parent=self, product=p, mode=mode)
        if dlg.exec() == QDialog.Accepted:
            qty, note = dlg.result_values()
            try:
                db.adjust_stock(pid, qty, note, operation=mode)
            except ValueError as e:
                QMessageBox.warning(self, "操作失败", str(e))
                return
            self.dataChanged.emit()
            self.refresh()

    def _export(self):
        rows = self._last_rows
        data = [
            [r["name"], r["model"], r["primary_name"] or "未分类",
             r["category_name"] or "未分类", r["unit"] or "个",
             r["stock"], r["min_stock"], r["note"]]
            for r in rows
        ]
        export_to_excel(
            ["产品名称", "型号", "一级分类", "二级分类", "单位", "当前库存", "最低库存", "备注"],
            data, "产品库存.xlsx", self,
        )


class ProductDialog(QDialog):
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self._faded = False
        self.setWindowTitle("编辑产品" if product else "新增产品")
        self.setMinimumWidth(460)
        form = QFormLayout(self)
        form.setContentsMargins(22, 20, 22, 18)
        form.setSpacing(12)

        self.name = QLineEdit()
        self.model = QLineEdit()
        self.primary_combo = ModernCombo()
        self.secondary_combo = ModernCombo()
        self.unit = ModernCombo()
        self.unit.setEditable(True)
        self.unit.addItems(db.DEFAULT_UNITS)

        self.stock = QDoubleSpinBox()
        self.stock.setRange(0, 1e9)
        self.stock.setDecimals(3)
        self.min_stock = QDoubleSpinBox()
        self.min_stock.setRange(0, 1e9)
        self.min_stock.setDecimals(3)
        self.note = QLineEdit()

        form.addRow("产品名称 *", self.name)
        form.addRow("型号 / 规格", self.model)
        form.addRow("一级分类", self.primary_combo)
        form.addRow("二级分类", self.secondary_combo)
        form.addRow("单位", self.unit)
        form.addRow("当前库存", self.stock)
        form.addRow("最低库存(预警)", self.min_stock)
        form.addRow("备注", self.note)

        self.primary_combo.currentIndexChanged.connect(self._on_primary_changed)
        self._reload_primary()

        if product:
            self.name.setText(product["name"])
            self.model.setText(product["model"] or "")
            self._set_category(product["category_id"])
            self.unit.setCurrentText(product["unit"] or "个")
            self.stock.setValue(product["stock"])
            self.min_stock.setValue(product["min_stock"])
            self.note.setText(product["note"] or "")
            self.stock.setEnabled(False)
            self.stock.setToolTip("库存请通过列表页的「入库 / 出库 / 调整库存」修改")

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("保存")
        buttons.button(QDialogButtonBox.Ok).setObjectName("primary")
        buttons.button(QDialogButtonBox.Cancel).setText("取消")
        buttons.button(QDialogButtonBox.Cancel).setObjectName("ghost")
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._faded:
            self._faded = True
            fade_in_window(self)

    def _reload_primary(self):
        self.primary_combo.blockSignals(True)
        self.primary_combo.clear()
        for c in db.get_primary_categories():
            self.primary_combo.addItem(f"{icon_for(c['name'], True)} {c['name']}", c["id"])
        self.primary_combo.blockSignals(False)
        self._reload_secondary()

    def _reload_secondary(self):
        pid = self.primary_combo.currentData()
        self.secondary_combo.clear()
        for c in db.get_secondary_categories(pid):
            self.secondary_combo.addItem(f"{icon_for(c['name'], False)} {c['name']}", c["id"])

    def _on_primary_changed(self):
        self._reload_secondary()

    def _set_category(self, cat_id):
        parent_id = None
        for c in db.get_secondary_categories(None):
            if c["id"] == cat_id:
                parent_id = c["parent_id"]
                break
        if parent_id is not None:
            idx = self.primary_combo.findData(parent_id)
            self.primary_combo.setCurrentIndex(idx if idx >= 0 else 0)
        idx2 = self.secondary_combo.findData(cat_id)
        self.secondary_combo.setCurrentIndex(idx2 if idx2 >= 0 else 0)

    def _on_ok(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "提示", "请填写产品名称。")
            return
        if self.secondary_combo.currentData() is None:
            QMessageBox.warning(self, "提示", "请选择二级分类。")
            return
        self.accept()

    def data(self):
        return {
            "name": self.name.text().strip(),
            "model": self.model.text().strip(),
            "category_id": self.secondary_combo.currentData(),
            "unit": self.unit.currentText().strip() or "个",
            "stock": self.stock.value(),
            "min_stock": self.min_stock.value(),
            "note": self.note.text().strip(),
        }


class StockDialog(QDialog):
    TITLES = {"in": "入库", "out": "出库", "adjust": "调整库存"}

    def __init__(self, parent=None, product=None, mode="in"):
        super().__init__(parent)
        self.mode = mode
        self._product = product
        self._faded = False
        self.setWindowTitle(f"{self.TITLES[mode]} - {product['name']}")
        self.setMinimumWidth(400)
        form = QFormLayout(self)
        form.setContentsMargins(22, 20, 22, 18)
        form.setSpacing(12)

        info = QLabel(f"当前库存：{fmt_qty(product['stock'])} {product['unit']}")
        form.addRow(info)

        self.qty = QDoubleSpinBox()
        self.qty.setRange(0, 1e9)
        self.qty.setDecimals(3)
        if mode == "adjust":
            self.qty.setValue(product["stock"])
        label = "数量" if mode != "adjust" else "调整为"
        form.addRow(label, self.qty)

        self.note = QLineEdit()
        self.note.setPlaceholderText("备注（可选）")
        form.addRow("备注", self.note)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("确定")
        buttons.button(QDialogButtonBox.Ok).setObjectName("primary")
        buttons.button(QDialogButtonBox.Cancel).setText("取消")
        buttons.button(QDialogButtonBox.Cancel).setObjectName("ghost")
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._faded:
            self._faded = True
            fade_in_window(self)

    def _on_ok(self):
        if self.mode == "out" and self.qty.value() > self._product["stock"]:
            QMessageBox.warning(self, "提示", "出库数量不能超过当前库存。")
            return
        self.accept()

    def result_values(self):
        return self.qty.value(), self.note.text().strip()
