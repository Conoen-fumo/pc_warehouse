# -*- coding: utf-8 -*-
"""通用小工具。"""


def fmt_qty(q) -> str:
    """把数量格式化成好看的字面量：整数不带小数点，小数最多保留 3 位。"""
    try:
        q = round(float(q), 3)
    except (TypeError, ValueError):
        return str(q)
    if q == int(q):
        return str(int(q))
    return f"{q:.3f}".rstrip("0").rstrip(".")
