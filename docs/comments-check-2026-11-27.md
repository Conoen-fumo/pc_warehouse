# 注释检查报告 · 2026-11-27

- 检查范围：git 跟踪的 13 个非空 .py 文件（widgets/__init__.py 为空，不计），共 147 个函数
- 检查方式：`scan.py` 脚本统计注释密度 + 人工逐段核对注释准确性与可读性
- 结论：**注释整体偏少（98/147 个函数缺说明、103 个函数密度不达标），但没有发现「注释说错话」的硬伤——说错的比缺失更危险，这一点本项目是干净的。主要问题是关键计算缺「为什么」的解释、专业术语没解释。**

## 定量结果（scan.py 全量输出）

| 文件 | 函数 | 行 | 代码行 | 注释 | 密度 | 说明 | 标签 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| database.py | app_dir | 12 | 4 | 2 | 33% | 有 | 正常 |
| database.py | ensure_data_dir | 25 | 2 | 0 | 0% | 无 | 缺说明 |
| database.py | get_conn | 29 | 6 | 0 | 0% | 无 | 缺说明、密度偏少 |
| database.py | init_db | 52 | 29 | 2 | 6% | 有 | 密度偏少 |
| database.py | _mark_builtin_existing | 123 | 15 | 0 | 0% | 有 | 密度偏少 |
| database.py | get_primary_categories | 142 | 7 | 0 | 0% | 有 | 密度偏少 |
| database.py | get_secondary_categories | 151 | 13 | 0 | 0% | 无 | 缺说明、密度偏少 |
| database.py | get_category | 170 | 5 | 0 | 0% | 无 | 缺说明 |
| database.py | is_builtin_category | 177 | 3 | 0 | 0% | 无 | 缺说明 |
| database.py | add_category | 182 | 10 | 0 | 0% | 有 | 密度偏少 |
| database.py | rename_category | 195 | 7 | 0 | 0% | 无 | 缺说明、密度偏少 |
| database.py | delete_category | 204 | 7 | 1 | 12% | 有 | 密度偏少 |
| database.py | count_products_in_category | 214 | 21 | 1 | 5% | 有 | 密度偏少 |
| database.py | add_product | 243 | 17 | 0 | 0% | 有 | 密度偏少 |
| database.py | update_product | 266 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| database.py | delete_product | 281 | 5 | 0 | 0% | 无 | 缺说明 |
| database.py | get_products | 288 | 17 | 0 | 0% | 有 | 密度偏少 |
| database.py | get_product | 314 | 5 | 0 | 0% | 无 | 缺说明 |
| database.py | adjust_stock | 322 | 31 | 0 | 0% | 有 | 密度偏少 |
| database.py | get_transactions | 363 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| database.py | get_stats_by_category | 382 | 7 | 0 | 0% | 有 | 密度偏少 |
| database.py | get_stats_by_primary | 402 | 7 | 0 | 0% | 有 | 密度偏少 |
| database.py | count_uncategorized | 422 | 8 | 0 | 0% | 有 | 密度偏少 |
| database.py | get_overview | 433 | 11 | 0 | 0% | 有 | 密度偏少 |
| export.py | export_to_excel | 8 | 28 | 2 | 7% | 有 | 密度偏少 |
| icons.py | icon_for | 60 | 5 | 0 | 0% | 有 | 正常 |
| main.py | main | 12 | 11 | 0 | 0% | 无 | 缺说明、密度偏少 |
| utils.py | fmt_qty | 5 | 8 | 0 | 0% | 有 | 密度偏少 |
| widgets/anim.py | AnimatedButton.__init__ | 10 | 6 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/anim.py | AnimatedButton._apply_press | 17 | 5 | 1 | 17% | 有 | 正常 |
| widgets/anim.py | AnimatedButton._animate_to | 24 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/anim.py | AnimatedButton.mousePressEvent | 30 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/anim.py | AnimatedButton.mouseReleaseEvent | 34 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/anim.py | fade_in_widget | 39 | 18 | 1 | 5% | 有 | 密度偏少 |
| widgets/anim.py | fade_in_widget._finished | 50 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/anim.py | fade_in_window | 62 | 10 | 0 | 0% | 有 | 密度偏少 |
| widgets/anim.py | count_up | 75 | 13 | 0 | 0% | 有 | 密度偏少 |
| widgets/anim.py | TableFiller.__init__ | 94 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/anim.py | TableFiller.start | 104 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/anim.py | TableFiller._tick | 117 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/anim.py | TableFiller.stop | 127 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/category_page.py | CategoryRow.__init__ | 18 | 23 | 1 | 4% | 有 | 密度偏少 |
| widgets/category_page.py | CategoryPage.__init__ | 51 | 4 | 0 | 0% | 无 | 缺说明 |
| widgets/category_page.py | CategoryPage._build_ui | 56 | 59 | 2 | 3% | 有 | 密度偏少 |
| widgets/category_page.py | CategoryPage._make_card | 126 | 11 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._selected_primary_id | 139 | 3 | 0 | 0% | 有 | 正常 |
| widgets/category_page.py | CategoryPage._selected_secondary_id | 143 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/category_page.py | CategoryPage._item_builtin | 147 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/category_page.py | CategoryPage._update_buttons | 151 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._add_row | 165 | 13 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage.refresh | 179 | 14 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._on_primary_changed | 194 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/category_page.py | CategoryPage._load_secondary | 197 | 7 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._add_primary | 206 | 6 | 0 | 0% | 有 | 密度偏少 |
| widgets/category_page.py | CategoryPage._rename_primary | 213 | 14 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._del_primary | 228 | 18 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._add_secondary | 248 | 10 | 0 | 0% | 有 | 密度偏少 |
| widgets/category_page.py | CategoryPage._rename_secondary | 259 | 14 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/category_page.py | CategoryPage._del_secondary | 274 | 17 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/main_window.py | ClickableFrame.mousePressEvent | 24 | 4 | 0 | 0% | 无 | 缺说明 |
| widgets/main_window.py | MainWindow.__init__ | 159 | 86 | 4 | 4% | 有 | 密度偏少 |
| widgets/main_window.py | __init__.info_row | 219 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/main_window.py | MainWindow._on_nav_changed | 264 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/main_window.py | MainWindow.refresh_status | 274 | 8 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/main_window.py | MainWindow._on_info_clicked | 284 | 7 | 0 | 0% | 有 | 密度偏少 |
| widgets/main_window.py | MainWindow._open_snake_game | 292 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | ProductPage.__init__ | 25 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._build_ui | 39 | 81 | 3 | 4% | 有 | 密度偏少 |
| widgets/product_page.py | ProductPage._reload_primary | 135 | 10 | 0 | 0% | 有 | 密度偏少 |
| widgets/product_page.py | ProductPage._reload_secondary | 146 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._on_primary_changed | 156 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | ProductPage.refresh | 161 | 9 | 0 | 0% | 有 | 密度偏少 |
| widgets/product_page.py | ProductPage._load_table | 171 | 15 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._fill_row | 187 | 22 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._paint_low_row | 214 | 6 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._pulse | 221 | 6 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._selected_id | 229 | 6 | 0 | 0% | 有 | 密度偏少 |
| widgets/product_page.py | ProductPage._add | 236 | 8 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._edit | 245 | 13 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._delete | 259 | 13 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._stock | 273 | 16 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductPage._export | 290 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductDialog.__init__ | 305 | 50 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductDialog.showEvent | 362 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | ProductDialog._reload_primary | 368 | 7 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductDialog._reload_secondary | 376 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | ProductDialog._on_primary_changed | 382 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | ProductDialog._set_category | 385 | 11 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductDialog._on_ok | 397 | 8 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | ProductDialog.data | 406 | 10 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | StockDialog.__init__ | 421 | 30 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/product_page.py | StockDialog.showEvent | 456 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | StockDialog._on_ok | 462 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/product_page.py | StockDialog.result_values | 468 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/record_page.py | RecordPage.__init__ | 21 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/record_page.py | RecordPage._build_ui | 27 | 56 | 2 | 3% | 有 | 密度偏少 |
| widgets/record_page.py | RecordPage._rows | 93 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/record_page.py | RecordPage.refresh | 103 | 10 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/record_page.py | RecordPage._fill_row | 114 | 16 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/record_page.py | RecordPage._export | 132 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/snake_game.py | SnakeCanvas.__init__ | 34 | 8 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/snake_game.py | SnakeCanvas.reset | 44 | 15 | 1 | 6% | 有 | 密度偏少 |
| widgets/snake_game.py | SnakeCanvas.start | 61 | 7 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/snake_game.py | SnakeCanvas.stop | 69 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/snake_game.py | SnakeCanvas._update_speed | 73 | 2 | 0 | 0% | 有 | 正常 |
| widgets/snake_game.py | SnakeCanvas._spawn_food | 76 | 13 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/snake_game.py | SnakeCanvas._tick | 90 | 26 | 2 | 7% | 有 | 密度偏少 |
| widgets/snake_game.py | SnakeCanvas._finish | 124 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/snake_game.py | SnakeCanvas.keyPressEvent | 131 | 33 | 0 | 0% | 有 | 密度偏少 |
| widgets/snake_game.py | SnakeCanvas.paintEvent | 166 | 70 | 6 | 8% | 有 | 密度偏少 |
| widgets/snake_game.py | SnakeGameDialog.__init__ | 251 | 29 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/snake_game.py | SnakeGameDialog._load_best | 287 | 5 | 0 | 0% | 有 | 正常 |
| widgets/snake_game.py | SnakeGameDialog._save_best | 293 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/snake_game.py | SnakeGameDialog._on_score | 300 | 2 | 0 | 0% | 有 | 正常 |
| widgets/snake_game.py | SnakeGameDialog._on_game_over | 303 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/snake_game.py | SnakeGameDialog.showEvent | 306 | 4 | 0 | 0% | 无 | 缺说明 |
| widgets/snake_game.py | SnakeGameDialog.closeEvent | 311 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/stats_page.py | StatCard.__init__ | 28 | 23 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage.__init__ | 56 | 5 | 0 | 0% | 无 | 缺说明 |
| widgets/stats_page.py | StatsPage._build_ui | 62 | 54 | 3 | 5% | 有 | 密度偏少 |
| widgets/stats_page.py | StatsPage._make_card | 128 | 11 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._style_chart_view | 140 | 6 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._chart_entries | 147 | 20 | 0 | 0% | 有 | 密度偏少 |
| widgets/stats_page.py | StatsPage.refresh | 169 | 8 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._new_chart | 178 | 10 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._draw_bar | 189 | 37 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._draw_pie | 233 | 27 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._load_low_table | 263 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._fill_low_row | 273 | 12 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/stats_page.py | StatsPage._export | 288 | 11 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/ui_kit.py | _is_alive | 16 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/ui_kit.py | add_soft_shadow | 47 | 7 | 0 | 0% | 有 | 密度偏少 |
| widgets/ui_kit.py | _row_path | 57 | 25 | 0 | 0% | 有 | 密度偏少 |
| widgets/ui_kit.py | ModernTable.__init__ | 95 | 4 | 0 | 0% | 无 | 缺说明 |
| widgets/ui_kit.py | ModernTable.selected_row | 100 | 2 | 0 | 0% | 无 | 缺说明 |
| widgets/ui_kit.py | ModernTable.clear_selection | 103 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/ui_kit.py | ModernTable._set_row | 107 | 4 | 0 | 0% | 无 | 缺说明 |
| widgets/ui_kit.py | ModernTable.mousePressEvent | 112 | 7 | 1 | 12% | 有 | 密度偏少 |
| widgets/ui_kit.py | ModernTable.keyPressEvent | 121 | 3 | 0 | 0% | 无 | 缺说明 |
| widgets/ui_kit.py | ModernTableDelegate.__init__ | 129 | 9 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/ui_kit.py | ModernTableDelegate.eventFilter | 139 | 15 | 1 | 6% | 有 | 密度偏少 |
| widgets/ui_kit.py | ModernTableDelegate.paint | 156 | 42 | 1 | 2% | 有 | 密度偏少 |
| widgets/ui_kit.py | _PopupItemDelegate.paint | 209 | 20 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/ui_kit.py | _PopupItemDelegate.sizeHint | 232 | 4 | 0 | 0% | 无 | 缺说明 |
| widgets/ui_kit.py | ModernCombo.__init__ | 248 | 11 | 0 | 0% | 无 | 缺说明、密度偏少 |
| widgets/ui_kit.py | ModernCombo.showPopup | 260 | 14 | 1 | 7% | 有 | 密度偏少 |
| widgets/ui_kit.py | setup_table | 277 | 16 | 0 | 0% | 有 | 密度偏少 |

合计：函数 147 个；缺说明 98 个（66.7%）；代码超过 5 行且注释密度 < 25% 的 103 个。
口径：目标密度 30%，低于 25% 记为偏少；代码不超过 5 行的小函数只要求有说明。

## 问题清单

| # | 级别 | 位置 | 类型 | 问题 | 建议 |
| --- | --- | --- | --- | --- | --- |
| 1 | 中 | database.py:253 | 缺 why | `add_product` 里 `if stock:` 决定「只在初始库存非 0 时写一条『初始库存』流水」，这段没有注释；为什么 0 不写流水、为什么流水要单独记，读者看不出 | 补一句：「库存为 0 时不必写初始流水；非 0 时记一条 type='in' 的流水，保证流水与库存起点对得上」 |
| 2 | 中 | database.py:356 | 缺 why | `adjust_stock` 写流水时 `quantity = round(abs(after - before), 6)`，对 `adjust` 操作记的是「变化量的绝对值」，与 docstring 说的「变动数量（正数）」有微妙出入（设为相同值时是 0），未说明为何取 abs | 补充说明：quantity 统一记录「本次库存变化的绝对值」，入库/出库即数量本身，调整时是前后差值 |
| 3 | 中 | widgets/snake_game.py:74 | 缺 why | `_update_speed` 里 `150 - self._score * 3` 和下限 `70` 全是魔法数字，无注释解释速度如何随分数加快 | 注释：「初始 150ms 一步，每吃 1 分快 3ms，最快 70ms 一步」 |
| 4 | 中 | widgets/ui_kit.py:126-235 | 术语未解释 | 表格「委托（delegate）」、`QStyleOptionViewItem`、`CE_ItemViewItem`、`eventFilter` 等概念只写了「做什么」，没解释「委托是什么、为什么自定义」；这是全项目最难懂的文件，而它恰恰是界面核心 | 在类 docstring 用一句人话解释「委托 = Qt 委托我们替它画每一个单元格的钩子」，关键绘制步骤补 why |
| 5 | 中 | widgets/anim.py:39-88 | 术语未解释 | `QGraphicsOpacityEffect`（透明效果）、`QPropertyAnimation`（属性动画）、`QEasingCurve`（缓动曲线）首次出现无解释，docstring 只说「淡入出现」 | 首次出现处用一句话解释这些术语 |
| 6 | 低 | database.py:25、29、281、314 等多处 | 缺说明 | 大量 5 行以内的小函数（`ensure_data_dir`、`get_category`、`is_builtin_category`、`delete_product`、`get_product`）无任何说明 | 这些小函数至少补一行 docstring，说明「返回什么 / 干什么」 |
| 7 | 低 | widgets/product_page.py:305-470 | 缺说明 | `ProductDialog`、`StockDialog` 的 `__init__` 各 50/30 行，整类无 docstring，字段含义（`stock` 编辑时禁用、`adjust` 模式默认值）靠读代码才懂 | 补类 docstring，说明三个操作模式（in/out/adjust）下对话框行为差异 |
| 8 | 提示 | 全仓库 | 可读性 | 大部分注释是「做了什么」（what），缺「为什么」（why）；例如 `_pulse` 无注释说明低库存行为何每 1.1 秒闪一次 | 优先给「涉及数据正确性、删除、绘制」的地方补 why，而不是逐行凑数 |

## 已确认没问题的地方

- **没有「注释与代码矛盾」的硬伤**：逐条核对了 `adjust_stock` 的三种操作、`delete_category` 的级联删除后果、`_tick` 的「尾巴下一格允许进入」、`_mark_builtin_existing` 的「同名同位置」、`fade_in_widget` 的「结束移除效果」、`count_up` 的「从 0 滚动」等注释，均与代码一致。
- **阈值与文档一致**：CLAUDE.md 里「连点间隔 < 0.9 秒」与代码 `main_window.py:286` 的 `0.9` 一致；「越吃越快」与 `_update_speed` 一致。
- **无过期 TODO/FIXME、无被整段注释掉的旧代码**（`main_window.py` 里的 `#xxx` 是 QSS 选择器注释，不是死代码）。

## 说明

本次为只读检查，未修改任何代码。补注释的优先级建议：先补上表 1~3 的「why」，再补 4~5 的术语解释，最后给缺说明的小函数加一行 docstring。**不要为了凑 30% 密度写废话注释，宁可少而准。** 是否补、按什么顺序补由用户拍板；报告未纳入 git。
