# -*- coding: utf-8 -*-
"""导出到 Excel 的通用工具。"""
from PySide6.QtWidgets import QFileDialog, QMessageBox
from openpyxl import Workbook
from openpyxl.styles import Font


def export_to_excel(headers, rows, default_name, parent=None, title="导出 Excel") -> bool:
    """把 rows（二维列表）写入 .xlsx 文件。返回是否成功导出。"""
    if not rows:
        QMessageBox.information(parent, "提示", "当前没有可导出的数据。")
        return False

    path, _ = QFileDialog.getSaveFileName(
        parent, title, default_name, "Excel 文件 (*.xlsx)"
    )
    if not path:
        return False

    wb = Workbook()
    ws = wb.active
    ws.title = "数据"
    ws.append(headers)
    for r in rows:
        ws.append(["" if v is None else v for v in r])

    # 表头加粗
    for c in ws[1]:
        c.font = Font(bold=True)

    # 简单自适应列宽
    for col_idx in range(1, len(headers) + 1):
        letter = ws.cell(row=1, column=col_idx).column_letter
        max_len = len(str(headers[col_idx - 1]))
        for row in ws.iter_rows(min_col=col_idx, max_col=col_idx, min_row=2):
            for cell in row:
                if cell.value is not None:
                    max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[letter].width = min(max(max_len + 4, 10), 40)

    wb.save(path)
    QMessageBox.information(parent, "成功", f"已导出到：\n{path}")
    return True
