# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QInputDialog, QMessageBox, QLabel, QFrame,
)
import database as db
from icons import icon_for
from widgets.anim import AnimatedButton


LOCK_HINT = "🔒 系统自带分类：不能改名或删除，但可以在它下面新增你自己的小类。"


class CategoryRow(QWidget):
    """列表里的一行：图标 + 名称 + 锁定标记 + 数量徽标。"""

    def __init__(self, icon, name, count, builtin):
        super().__init__()
        # 让鼠标点击穿透到列表项，保证能选中
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        h = QHBoxLayout(self)
        h.setContentsMargins(14, 0, 10, 0)
        h.setSpacing(10)

        ic = QLabel(icon)
        ic.setFixedWidth(24)
        ic.setStyleSheet("font-size: 16px;")
        h.addWidget(ic)

        nm = QLabel(name)
        nm.setStyleSheet("font-size: 13px; color: #0f172a;")
        h.addWidget(nm, 1)

        if builtin:
            lock = QLabel("🔒")
            lock.setStyleSheet("font-size: 12px;")
            h.addWidget(lock)

        badge = QLabel(str(count))
        badge.setObjectName("badge")
        badge.setAlignment(Qt.AlignCenter)
        badge.setFixedHeight(22)
        badge.setMinimumWidth(30)
        h.addWidget(badge)


class CategoryPage(QWidget):
    dataChanged = Signal()

    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(2)
        title = QLabel("分类管理")
        title.setObjectName("pageTitle")
        sub = QLabel("两级分类：先选左边的大类，再管理右边的细分类")
        sub.setObjectName("pageSub")
        header.addWidget(title)
        header.addWidget(sub)
        root.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(16)

        # ---------- 一级分类卡片 ----------
        left_card, left_body = self._make_card("一级大类")
        self.primary_list = QListWidget()
        self.primary_list.currentRowChanged.connect(self._on_primary_changed)
        left_body.addWidget(self.primary_list, 1)

        lb = QHBoxLayout()
        lb.setSpacing(4)
        self.btn_add_primary = AnimatedButton("＋ 添加")
        self.btn_add_primary.setObjectName("primary")
        self.btn_rename_primary = AnimatedButton("重命名")
        self.btn_rename_primary.setObjectName("ghost")
        self.btn_del_primary = AnimatedButton("删除")
        self.btn_del_primary.setObjectName("danger")
        self.btn_add_primary.clicked.connect(self._add_primary)
        self.btn_rename_primary.clicked.connect(self._rename_primary)
        self.btn_del_primary.clicked.connect(self._del_primary)
        for b in (self.btn_add_primary, self.btn_rename_primary, self.btn_del_primary):
            lb.addWidget(b)
        lb.addStretch(1)
        left_body.addLayout(lb)
        body.addWidget(left_card, 1)

        # ---------- 二级分类卡片 ----------
        right_card, right_body = self._make_card("二级小类")
        self.secondary_list = QListWidget()
        self.secondary_list.currentRowChanged.connect(self._update_buttons)
        right_body.addWidget(self.secondary_list, 1)

        rb = QHBoxLayout()
        rb.setSpacing(4)
        self.btn_add_secondary = AnimatedButton("＋ 添加")
        self.btn_add_secondary.setObjectName("primary")
        self.btn_rename_secondary = AnimatedButton("重命名")
        self.btn_rename_secondary.setObjectName("ghost")
        self.btn_del_secondary = AnimatedButton("删除")
        self.btn_del_secondary.setObjectName("danger")
        self.btn_add_secondary.clicked.connect(self._add_secondary)
        self.btn_rename_secondary.clicked.connect(self._rename_secondary)
        self.btn_del_secondary.clicked.connect(self._del_secondary)
        for b in (self.btn_add_secondary, self.btn_rename_secondary, self.btn_del_secondary):
            rb.addWidget(b)
        rb.addStretch(1)
        right_body.addLayout(rb)
        body.addWidget(right_card, 1)

        root.addLayout(body, 1)

        hint = QLabel(LOCK_HINT)
        hint.setObjectName("hintText")
        root.addWidget(hint)

    @staticmethod
    def _make_card(title_text):
        card = QFrame()
        card.setObjectName("card")
        body = QVBoxLayout(card)
        body.setContentsMargins(14, 14, 14, 12)
        body.setSpacing(8)
        title = QLabel(title_text)
        title.setObjectName("sectionTitle")
        body.addWidget(title)
        return card, body

    # ---------- 数据 ----------
    def _selected_primary_id(self):
        it = self.primary_list.currentItem()
        return it.data(Qt.UserRole) if it else None

    def _selected_secondary_id(self):
        it = self.secondary_list.currentItem()
        return it.data(Qt.UserRole) if it else None

    @staticmethod
    def _item_builtin(item):
        return bool(item and item.data(Qt.UserRole + 1))

    def _update_buttons(self, *_):
        p_item = self.primary_list.currentItem()
        pid = p_item.data(Qt.UserRole) if p_item else None
        p_locked = self._item_builtin(p_item)
        self.btn_rename_primary.setEnabled(pid is not None and not p_locked)
        self.btn_del_primary.setEnabled(pid is not None and not p_locked)

        s_item = self.secondary_list.currentItem()
        sid = s_item.data(Qt.UserRole) if s_item else None
        s_locked = self._item_builtin(s_item)
        self.btn_add_secondary.setEnabled(pid is not None)
        self.btn_rename_secondary.setEnabled(sid is not None and not s_locked)
        self.btn_del_secondary.setEnabled(sid is not None and not s_locked)

    def _add_row(self, list_widget, cat, is_primary):
        n = db.count_products_in_category(cat["id"])
        builtin = bool(cat.get("is_builtin"))
        row = CategoryRow(icon_for(cat["name"], is_primary), cat["name"], n, builtin)
        item = QListWidgetItem()
        item.setData(Qt.UserRole, cat["id"])
        item.setData(Qt.UserRole + 1, builtin)
        item.setSizeHint(QSize(0, 46))
        item.setToolTip(
            "系统自带分类：不能改名或删除" if builtin else "自定义分类：可以自由改名或删除"
        )
        list_widget.addItem(item)
        list_widget.setItemWidget(item, row)

    def refresh(self):
        sel = self._selected_primary_id()
        self.primary_list.blockSignals(True)
        self.primary_list.clear()
        for c in db.get_primary_categories():
            self._add_row(self.primary_list, c, True)
        row = 0
        for i in range(self.primary_list.count()):
            if self.primary_list.item(i).data(Qt.UserRole) == sel:
                row = i
                break
        self.primary_list.setCurrentRow(row)
        self.primary_list.blockSignals(False)
        self._load_secondary()

    def _on_primary_changed(self, _row):
        self._load_secondary()

    def _load_secondary(self):
        pid = self._selected_primary_id()
        self.secondary_list.clear()
        if pid is not None:
            for c in db.get_secondary_categories(pid):
                self._add_row(self.secondary_list, c, False)
        self._update_buttons()

    # ---------- 一级分类操作 ----------
    def _add_primary(self):
        name, ok = QInputDialog.getText(self, "添加一级分类", "分类名称：")
        if ok and name.strip():
            db.add_category(name.strip(), None)
            self.dataChanged.emit()
            self.refresh()

    def _rename_primary(self):
        pid = self._selected_primary_id()
        if pid is None:
            QMessageBox.information(self, "提示", "请先选择一个一级分类。")
            return
        name, ok = QInputDialog.getText(self, "重命名一级分类", "新名称：")
        if ok and name.strip():
            try:
                db.rename_category(pid, name.strip())
            except db.BuiltinLockedError as e:
                QMessageBox.warning(self, "无法修改", str(e))
                return
            self.dataChanged.emit()
            self.refresh()

    def _del_primary(self):
        pid = self._selected_primary_id()
        if pid is None:
            QMessageBox.information(self, "提示", "请先选择一个一级分类。")
            return
        n = db.count_products_in_category(pid)
        msg = "删除该一级分类会同时删除其下所有二级分类。"
        if n:
            msg += f"\n该分类下有 {n} 个产品，删除后这些产品会变为「未分类」。"
        msg += "\n\n确定删除吗？"
        if QMessageBox.question(self, "确认删除", msg) == QMessageBox.Yes:
            try:
                db.delete_category(pid)
            except db.BuiltinLockedError as e:
                QMessageBox.warning(self, "无法删除", str(e))
                return
            self.dataChanged.emit()
            self.refresh()

    # ---------- 二级分类操作 ----------
    def _add_secondary(self):
        pid = self._selected_primary_id()
        if pid is None:
            QMessageBox.information(self, "提示", "请先在左侧选择一个一级分类。")
            return
        name, ok = QInputDialog.getText(self, "添加二级分类", "小类名称：")
        if ok and name.strip():
            db.add_category(name.strip(), pid)
            self.dataChanged.emit()
            self.refresh()

    def _rename_secondary(self):
        sid = self._selected_secondary_id()
        if sid is None:
            QMessageBox.information(self, "提示", "请先选择一个二级分类。")
            return
        name, ok = QInputDialog.getText(self, "重命名二级分类", "新名称：")
        if ok and name.strip():
            try:
                db.rename_category(sid, name.strip())
            except db.BuiltinLockedError as e:
                QMessageBox.warning(self, "无法修改", str(e))
                return
            self.dataChanged.emit()
            self.refresh()

    def _del_secondary(self):
        sid = self._selected_secondary_id()
        if sid is None:
            QMessageBox.information(self, "提示", "请先选择一个二级分类。")
            return
        n = db.count_products_in_category(sid)
        msg = "确定删除该二级分类吗？"
        if n:
            msg += f"\n该分类下有 {n} 个产品，删除后这些产品会变为「未分类」。"
        if QMessageBox.question(self, "确认删除", msg) == QMessageBox.Yes:
            try:
                db.delete_category(sid)
            except db.BuiltinLockedError as e:
                QMessageBox.warning(self, "无法删除", str(e))
                return
            self.dataChanged.emit()
            self.refresh()
