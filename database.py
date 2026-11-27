# -*- coding: utf-8 -*-
"""
数据库模块：负责本地 SQLite 数据库的创建、默认分类初始化，
以及产品、分类、出入库流水的增删改查。
数据保存在程序目录下的 data/inventory.db 文件中。
"""
import os
import sqlite3
import sys
from datetime import datetime


def app_dir() -> str:
    """返回程序所在目录（打包成 exe 后也能正确找到）。"""
    if getattr(sys, "frozen", False):
        # 打包后的 exe 所在目录
        return os.path.dirname(sys.executable)
    # 源码运行时：本文件所在目录
    return os.path.dirname(os.path.abspath(__file__))


DATA_DIR = os.path.join(app_dir(), "data")
DB_PATH = os.path.join(DATA_DIR, "inventory.db")


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


# 升级前最多保留几份数据库备份（更老的会自动删掉，免得占空间）
BACKUP_KEEP = 3


def _backup_before_migration(conn) -> str | None:
    """升级数据库结构之前，先把整个数据库复制一份。

    文件名带时间戳（inventory.db.bak-20261127-193000），这样每次升级前的状态
    都留得住；只保留最近 BACKUP_KEEP 份。用 SQLite 自带的 backup 接口复制，
    比直接拷文件更稳（不会拷到写了一半的数据）。
    """
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = f"{DB_PATH}.bak-{stamp}"
    # 同一秒内连续调用会重名，加个序号区分
    n = 1
    while os.path.exists(target):
        target = f"{DB_PATH}.bak-{stamp}-{n}"
        n += 1
    try:
        bak = sqlite3.connect(target)
        try:
            conn.backup(bak)
        finally:
            bak.close()
    except (sqlite3.Error, OSError):
        # 备份失败不能让程序起不来，但要明确提醒用户
        print(f"警告：升级前备份数据库失败，未能生成 {target}", file=sys.stderr)
        return None
    _prune_backups()
    return target


def _prune_backups():
    """只保留最近的 BACKUP_KEEP 份升级备份，更老的删掉。"""
    folder = os.path.dirname(DB_PATH)
    prefix = os.path.basename(DB_PATH) + ".bak-"
    backups = sorted(
        (name for name in os.listdir(folder) if name.startswith(prefix)),
        reverse=True,  # 文件名里的时间戳可以直接按字符串排序
    )
    for name in backups[BACKUP_KEEP:]:
        try:
            os.remove(os.path.join(folder, name))
        except OSError:
            pass


def get_conn() -> sqlite3.Connection:
    ensure_data_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------- 默认分类（首次运行写入） ----------
DEFAULT_CATEGORIES = [
    ("核心部件", ["处理器(CPU)", "主板", "内存", "显卡", "硬盘", "电源", "机箱", "散热器"]),
    ("外设", ["键盘", "鼠标", "显示器", "音箱/耳机", "摄像头", "游戏手柄"]),
    ("线材连接", ["数据线", "电源线", "网线", "转接头/扩展坞"]),
    ("网络设备", ["路由器", "交换机", "网卡", "无线网卡"]),
    ("存储介质", ["U盘", "移动硬盘", "内存卡"]),
    ("配件耗材", ["螺丝/五金", "硅脂/散热垫", "理线/绑带", "清洁用品"]),
    ("其他", ["其他"]),
]

# 常用单位（录入产品时可选，也允许手动输入）
DEFAULT_UNITS = ["个", "条", "块", "套", "盒", "包", "卷", "米", "张", "对", "件", "台"]


def init_db():
    """建表 + 首次运行写入默认分类。"""
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id  INTEGER,               -- NULL 表示一级大类，否则指向一级分类 id
            name       TEXT NOT NULL,
            sort_order INTEGER DEFAULT 0,
            is_builtin INTEGER NOT NULL DEFAULT 0,  -- 1 = 系统自带（不许改名/删除）
            FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,               -- 产品名称
            model       TEXT DEFAULT '',             -- 型号 / 规格
            category_id INTEGER,                     -- 二级分类 id
            unit        TEXT NOT NULL DEFAULT '个',  -- 单位
            stock       REAL NOT NULL DEFAULT 0,     -- 当前库存
            min_stock   REAL NOT NULL DEFAULT 0,     -- 最低库存（用于预警）
            note        TEXT DEFAULT '',             -- 备注
            created_at  TEXT DEFAULT (datetime('now','localtime')),
            updated_at  TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id   INTEGER,
            type         TEXT NOT NULL,       -- in 入库 / out 出库 / adjust 调整
            quantity     REAL NOT NULL,       -- 变动数量（正数）
            stock_before REAL NOT NULL,
            stock_after  REAL NOT NULL,
            note         TEXT DEFAULT '',
            created_at   TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
        );
        """
    )

    # 旧版本数据库升级：补上 is_builtin 列，并把自带分类标记出来。
    # 升级会改表结构，所以先整库备份一份（备份失败不拦启动，只打警告）。
    cols = [r["name"] for r in cur.execute("PRAGMA table_info(categories)")]
    if "is_builtin" not in cols:
        _backup_before_migration(conn)
        cur.execute(
            "ALTER TABLE categories ADD COLUMN is_builtin INTEGER NOT NULL DEFAULT 0"
        )
    # 不管这次是不是刚升级，都按默认分类名单重新标记一遍。
    # 原因：如果上次升级中途失败（列加上了、标记没跑完），下次启动能自动补上，
    # 避免自带分类悄悄变成"可改名、可删除"。重复执行没有副作用：
    # 只按"同名 + 同一个父分类"匹配，不会误伤用户自建的分类。
    _mark_builtin_existing(cur)

    # 首次运行：分类表为空则写入默认分类
    cur.execute("SELECT COUNT(*) AS c FROM categories")
    if cur.fetchone()["c"] == 0:
        for order, (primary, subs) in enumerate(DEFAULT_CATEGORIES):
            cur.execute(
                "INSERT INTO categories (parent_id, name, sort_order, is_builtin) "
                "VALUES (NULL, ?, ?, 1)",
                (primary, order),
            )
            pid = cur.lastrowid
            for sub_order, sub in enumerate(subs):
                cur.execute(
                    "INSERT INTO categories (parent_id, name, sort_order, is_builtin) "
                    "VALUES (?, ?, ?, 1)",
                    (pid, sub, sub_order),
                )
    conn.commit()
    conn.close()


def _mark_builtin_existing(cur):
    """把旧数据库里已经存在的、与默认分类同名同位置的分类标记为自带。"""
    for primary, subs in DEFAULT_CATEGORIES:
        row = cur.execute(
            "SELECT id FROM categories WHERE parent_id IS NULL AND name = ?",
            (primary,),
        ).fetchone()
        if row is None:
            continue
        pid = row["id"]
        cur.execute("UPDATE categories SET is_builtin = 1 WHERE id = ?", (pid,))
        for sub in subs:
            cur.execute(
                "UPDATE categories SET is_builtin = 1 WHERE parent_id = ? AND name = ?",
                (pid, sub),
            )


# ---------- 分类 ----------
def get_primary_categories():
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM categories WHERE parent_id IS NULL ORDER BY sort_order, id"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_secondary_categories(primary_id=None):
    conn = get_conn()
    if primary_id is None:
        rows = conn.execute(
            "SELECT * FROM categories WHERE parent_id IS NOT NULL ORDER BY sort_order, id"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM categories WHERE parent_id = ? ORDER BY sort_order, id",
            (primary_id,),
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


class BuiltinLockedError(Exception):
    """系统自带的分类不允许改名或删除。"""


def get_category(cat_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM categories WHERE id = ?", (cat_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def is_builtin_category(cat_id) -> bool:
    cat = get_category(cat_id)
    return bool(cat and cat.get("is_builtin"))


def add_category(name, parent_id=None):
    """新增分类。用户自己新增的分类 is_builtin=0，可自由改名/删除。"""
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO categories (parent_id, name, is_builtin) VALUES (?, ?, 0)",
        (parent_id, name),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def rename_category(cat_id, new_name):
    if is_builtin_category(cat_id):
        raise BuiltinLockedError("系统自带的分类不能改名。")
    conn = get_conn()
    conn.execute("UPDATE categories SET name = ? WHERE id = ?", (new_name, cat_id))
    conn.commit()
    conn.close()


def delete_category(cat_id):
    # 删除一级分类会级联删除其下二级分类；相关产品会变为“未分类”
    if is_builtin_category(cat_id):
        raise BuiltinLockedError("系统自带的分类不能删除。")
    conn = get_conn()
    conn.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
    conn.commit()
    conn.close()


def count_products_in_category(cat_id):
    """统计某分类（含其子分类）下的产品数量。"""
    conn = get_conn()
    if cat_id is None:
        conn.close()
        return 0
    # 一级分类：统计其所有二级分类下的产品
    row = conn.execute(
        "SELECT parent_id FROM categories WHERE id = ?", (cat_id,)
    ).fetchone()
    is_primary = row is not None and row["parent_id"] is None
    if is_primary:
        n = conn.execute(
            """
            SELECT COUNT(*) AS c FROM products p
            JOIN categories c ON p.category_id = c.id
            WHERE c.parent_id = ?
            """,
            (cat_id,),
        ).fetchone()["c"]
    else:
        n = conn.execute(
            "SELECT COUNT(*) AS c FROM products WHERE category_id = ?", (cat_id,)
        ).fetchone()["c"]
    conn.close()
    return n


# ---------- 产品 ----------
def add_product(name, category_id, unit="个", model="", stock=0.0, min_stock=0.0, note=""):
    conn = get_conn()
    cur = conn.execute(
        """
        INSERT INTO products (name, model, category_id, unit, stock, min_stock, note)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (name, model, category_id, unit, stock, min_stock, note),
    )
    pid = cur.lastrowid
    if stock:
        conn.execute(
            """
            INSERT INTO transactions (product_id, type, quantity, stock_before, stock_after, note)
            VALUES (?, 'in', ?, 0, ?, '初始库存')
            """,
            (pid, stock, stock),
        )
    conn.commit()
    conn.close()
    return pid


def update_product(pid, name, category_id, unit, model, min_stock, note):
    conn = get_conn()
    conn.execute(
        """
        UPDATE products
        SET name=?, model=?, category_id=?, unit=?, min_stock=?, note=?,
            updated_at=datetime('now','localtime')
        WHERE id=?
        """,
        (name, model, category_id, unit, min_stock, note, pid),
    )
    conn.commit()
    conn.close()


def delete_product(pid):
    conn = get_conn()
    conn.execute("DELETE FROM products WHERE id = ?", (pid,))
    conn.commit()
    conn.close()


def get_products(search="", category_id=None, only_low_stock=False):
    """查询产品列表，带分类名称。"""
    conn = get_conn()
    sql = """
        SELECT p.*, c.name AS category_name, pc.name AS primary_name, pc.id AS primary_id
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN categories pc ON c.parent_id = pc.id
        WHERE 1=1
    """
    params = []
    if search:
        sql += " AND (p.name LIKE ? OR p.model LIKE ? OR p.note LIKE ?)"
        like = f"%{search}%"
        params += [like, like, like]
    if category_id is not None:
        sql += " AND p.category_id = ?"
        params.append(category_id)
    if only_low_stock:
        sql += " AND p.min_stock > 0 AND p.stock <= p.min_stock"
    sql += " ORDER BY pc.sort_order, pc.id, c.sort_order, c.id, p.name"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product(pid):
    conn = get_conn()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- 出入库 / 库存调整 ----------
def adjust_stock(pid, qty, note="", operation="in"):
    """
    修改库存并记录流水。
    operation: 'in' 入库(增加) / 'out' 出库(减少) / 'adjust' 直接设为某个值
    """
    conn = get_conn()
    row = conn.execute("SELECT stock FROM products WHERE id = ?", (pid,)).fetchone()
    if row is None:
        conn.close()
        raise ValueError("产品不存在")
    before = row["stock"]

    if operation == "in":
        after = round(before + qty, 6)
    elif operation == "out":
        after = round(before - qty, 6)
        if after < 0:
            conn.close()
            raise ValueError("库存不足，出库后数量为负数")
    elif operation == "adjust":
        after = round(qty, 6)
    else:
        conn.close()
        raise ValueError("未知操作")

    conn.execute(
        "UPDATE products SET stock=?, updated_at=datetime('now','localtime') WHERE id=?",
        (after, pid),
    )
    conn.execute(
        """
        INSERT INTO transactions (product_id, type, quantity, stock_before, stock_after, note)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (pid, operation, round(abs(after - before), 6), before, after, note),
    )
    conn.commit()
    conn.close()
    return after


def get_transactions(product_id=None, limit=500):
    conn = get_conn()
    sql = """
        SELECT t.*, p.name AS product_name, p.unit AS unit
        FROM transactions t
        LEFT JOIN products p ON t.product_id = p.id
    """
    params = []
    if product_id is not None:
        sql += " WHERE t.product_id = ?"
        params.append(product_id)
    sql += " ORDER BY t.id DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------- 统计 ----------
def get_stats_by_category():
    """每个二级分类下的产品数量与库存总和。"""
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT c.name AS cat_name, pc.name AS primary_name,
               COUNT(p.id) AS product_count,
               COALESCE(SUM(p.stock), 0) AS total_stock
        FROM categories c
        LEFT JOIN categories pc ON c.parent_id = pc.id
        LEFT JOIN products p ON p.category_id = c.id
        WHERE c.parent_id IS NOT NULL
        GROUP BY c.id
        ORDER BY pc.sort_order, c.sort_order, c.id
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stats_by_primary():
    """每个一级大类的产品数量与库存总和。"""
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT pc.id AS primary_id, pc.name AS primary_name,
               COUNT(p.id) AS product_count,
               COALESCE(SUM(p.stock), 0) AS total_stock
        FROM categories pc
        LEFT JOIN categories c ON c.parent_id = pc.id
        LEFT JOIN products p ON p.category_id = c.id
        WHERE pc.parent_id IS NULL
        GROUP BY pc.id
        ORDER BY pc.sort_order, pc.id
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def count_uncategorized():
    """统计没有分类（分类被删除）的产品。"""
    conn = get_conn()
    row = conn.execute(
        "SELECT COUNT(*) AS c, COALESCE(SUM(stock), 0) AS s "
        "FROM products WHERE category_id IS NULL"
    ).fetchone()
    conn.close()
    return {"count": row["c"], "stock": row["s"]}


def get_overview():
    """首页概览数据。"""
    conn = get_conn()
    total_products = conn.execute("SELECT COUNT(*) AS c FROM products").fetchone()["c"]
    total_stock = conn.execute(
        "SELECT COALESCE(SUM(stock),0) AS s FROM products"
    ).fetchone()["s"]
    low = conn.execute(
        "SELECT COUNT(*) AS c FROM products WHERE min_stock > 0 AND stock <= min_stock"
    ).fetchone()["c"]
    conn.close()
    return {"total_products": total_products, "total_stock": total_stock, "low_stock": low}
