# -*- coding: utf-8 -*-
"""database.py 的自动化测试：库存计算、分类锁定、删除分类、旧库升级。

每个测试都在 pytest 给的临时目录里用全新的数据库，绝不碰 data/ 和
dist/data/ 里的真实数据。

运行方式（在项目根目录）：
    python -m pytest tests -q
"""
import sqlite3

import pytest

import database as db


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """每个测试换一个临时目录当数据目录，保证互不影响。"""
    monkeypatch.setattr(db, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "inventory.db"))
    return tmp_path


def _category(name):
    """按名称找二级分类，找不到就报错（测试辅助函数）。"""
    for c in db.get_secondary_categories():
        if c["name"] == name:
            return c
    raise AssertionError(f"默认分类里找不到 {name}")


# ---------- 1. 库存计算 ----------
def test_stock_in_out_adjust_and_transaction_chain():
    """入库/出库/直接调整的数值要对，超量出库要被拒，流水前后要衔接。"""
    db.init_db()
    pid = db.add_product("测试内存条", _category("内存")["id"], stock=0)

    assert db.adjust_stock(pid, 10) == 10            # 入库 10
    assert db.adjust_stock(pid, 4, operation="out") == 6   # 出库 4
    assert db.adjust_stock(pid, 3, operation="adjust") == 3  # 直接改成 3

    # 出库超过库存：必须报错，而且库存一点都不能变
    with pytest.raises(ValueError):
        db.adjust_stock(pid, 999, operation="out")
    assert db.get_product(pid)["stock"] == 3

    # 流水必须首尾衔接：上一条的"变动后"= 下一条的"变动前"（按时间正序看）
    rows = list(reversed(db.get_transactions(pid)))
    assert len(rows) == 3
    previous = 0
    for row in rows:
        assert row["stock_before"] == previous
        previous = row["stock_after"]
    assert previous == 3


# ---------- 2. 自带分类锁定 ----------
def test_builtin_category_locked_but_user_category_free():
    """自带分类不许改名/删除；用户自建的分类随便改。"""
    db.init_db()
    mem = _category("内存")

    with pytest.raises(db.BuiltinLockedError):
        db.rename_category(mem["id"], "改成别的名字")
    with pytest.raises(db.BuiltinLockedError):
        db.delete_category(mem["id"])
    assert db.get_category(mem["id"])["name"] == "内存"

    # 自己新建的分类：改名、删除都允许
    cid = db.add_category("自建分类", mem["parent_id"])
    db.rename_category(cid, "自建分类-已改名")
    assert db.get_category(cid)["name"] == "自建分类-已改名"
    db.delete_category(cid)
    assert db.get_category(cid) is None


# ---------- 3. 删除分类后产品变"未分类" ----------
def test_delete_category_keeps_products_uncategorized():
    """删分类只影响分类，产品本身和库存不能丢。"""
    db.init_db()
    cid = db.add_category("临时分类", _category("内存")["parent_id"])
    pid = db.add_product("放在临时分类里的产品", cid, stock=5)

    db.delete_category(cid)

    product = db.get_product(pid)
    assert product is not None, "产品被误删了"
    assert product["category_id"] is None, "产品应变成未分类"
    assert product["stock"] == 5, "库存不能变"


# ---------- 4. 旧库升级 ----------
OLD_SCHEMA = """
CREATE TABLE categories (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_id  INTEGER,
    name       TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0,
    FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE CASCADE
);
CREATE TABLE products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    model       TEXT DEFAULT '',
    category_id INTEGER,
    unit        TEXT NOT NULL DEFAULT '个',
    stock       REAL NOT NULL DEFAULT 0,
    min_stock   REAL NOT NULL DEFAULT 0,
    note        TEXT DEFAULT '',
    created_at  TEXT DEFAULT (datetime('now','localtime')),
    updated_at  TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);
CREATE TABLE transactions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id   INTEGER,
    type         TEXT NOT NULL,
    quantity     REAL NOT NULL,
    stock_before REAL NOT NULL,
    stock_after  REAL NOT NULL,
    note         TEXT DEFAULT '',
    created_at   TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
);
"""


def _make_old_db(path):
    """造一个 old 版数据库：分类表没有 is_builtin 列，里面有一条产品和流水。"""
    conn = sqlite3.connect(path)
    conn.executescript(OLD_SCHEMA)
    conn.execute("INSERT INTO categories (parent_id, name, sort_order) "
                 "VALUES (NULL, '核心部件', 0)")
    core_id = conn.execute("SELECT id FROM categories").fetchone()[0]
    conn.execute("INSERT INTO categories (parent_id, name, sort_order) VALUES (?, ?, 0)",
                 (core_id, "内存"))
    mem_id = conn.execute(
        "SELECT id FROM categories WHERE name = '内存'").fetchone()[0]
    conn.execute(
        "INSERT INTO products (name, category_id, stock) VALUES ('老产品', ?, 7)",
        (mem_id,),
    )
    pid = conn.execute("SELECT id FROM products").fetchone()[0]
    conn.execute(
        "INSERT INTO transactions (product_id, type, quantity, stock_before, "
        "stock_after, note) VALUES (?, 'in', 7, 0, 7, '初始库存')",
        (pid,),
    )
    conn.commit()
    conn.close()


def test_old_database_upgrade_backs_up_and_marks_builtin(temp_db):
    """旧库升级：先备份、再改表、自带分类被标记，原有数据不丢。"""
    _make_old_db(str(temp_db / "inventory.db"))

    db.init_db()

    # 1) 升级前留下了备份
    backups = list(temp_db.glob("inventory.db.bak-*"))
    assert backups, "升级前没有生成备份文件"

    # 2) 默认分类被标记成自带（会锁改名/删除）
    mem = _category("内存")
    assert mem["is_builtin"] == 1
    assert db.get_primary_categories()[0]["is_builtin"] == 1

    # 3) 原有数据完好
    products = db.get_products()
    assert len(products) == 1
    assert products[0]["name"] == "老产品"
    assert products[0]["stock"] == 7
    assert len(db.get_transactions()) == 1

    # 4) 重复启动不应该再产生新备份（只有改表结构时才备份）
    db.init_db()
    assert len(list(temp_db.glob("inventory.db.bak-*"))) == len(backups)


# ---------- 5. 升级中断后的自动补救 ----------
def test_interrupted_upgrade_is_repaired_on_next_start():
    """模拟"列加上了、标记没跑完"：下次启动应自动补标，而不是永远跳过。"""
    db.init_db()
    # 把全部标记清零，模拟上次升级中断的状态
    conn = db.get_conn()
    conn.execute("UPDATE categories SET is_builtin = 0")
    conn.commit()
    conn.close()

    db.init_db()  # 再次启动

    assert all(c["is_builtin"] == 1 for c in db.get_primary_categories())
    assert all(c["is_builtin"] == 1 for c in db.get_secondary_categories())
