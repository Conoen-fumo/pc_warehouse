# 质量检查报告 · 2026-11-27

- 范围：git 跟踪的 13 个非空 .py（database.py / export.py / icons.py / main.py / utils.py + widgets/ 下 8 个）+ start.bat + requirements.txt + .gitignore；共 147 个函数；当前分支 feature/snake-game，commit 8790670
- 方式：静态人工审查 + 脚本统计（注释密度）；未运行程序、未装第三方工具、未联网
- 总评：**无严重/高危问题，代码结构清晰、数据逻辑正确，可以放心用；主要短板是「零自动化测试 + 注释密度偏低 + 配色常量两套真相」三件事。**

## 各维度结论

| 维度 | 结论（一句话） | 问题数（严/高/中/低/提示） |
| --- | --- | --- |
| 安全 | 无严重/高危；3 低危 + 3 提示，均为自用程序的防御性小问题 | 0/0/0/3/3 |
| 注释 | 无「说错话」的注释，但密度整体偏低（98/147 缺说明） | 0/0/4/2/1 |
| 重复与死代码 | 有 2 处近似代码块、1 处死函数、配色常量两套真相 | 0/0/3/3/0 |
| 错误处理与数据可靠性 | 逻辑基本正确；主要风险是旧库迁移无自动备份、个别异常被吞 | 0/0/1/4/2 |
| 可维护性 | 内嵌 125 行 QSS、短变量名、魔法数字偏多 | 0/0/1/2/1 |
| 测试覆盖 | 无任何测试文件/框架；只有 CLAUDE.md 记录的手工验证 | 0/0/1/0/0 |

## 问题清单

| # | 级别 | 维度 | 位置 | 问题 | 影响 | 建议 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 中 | 错误可靠性 | database.py:95-101 | 旧库升级（`ALTER TABLE` 加 `is_builtin` 列）前没有自动备份；且 ALTER 与 `_mark_builtin_existing` 若中途失败，下次启动因「列已存在」跳过重新标记 | 最坏情况：升级中断后自带分类失去「锁定」保护，变成可改名可删除；且无备份不好回滚 | 升级前自动把 `inventory.db` 复制成 `inventory.db.bak` 再迁移；或在 `_mark_builtin_existing` 里用「同名即标记」的幂等逻辑保证可重跑 |
| 2 | 中 | 重复与死代码 | widgets/category_page.py:126 与 widgets/stats_page.py:128 | `_make_card` 两个文件各写一遍，几乎逐行相同（建卡片 QFrame + 标题 label） | 改卡片样式要改两处，容易漏改不一致 | 抽到 ui_kit.py 成一个 `make_card(title)` 工具函数，两页共用 |
| 3 | 中 | 重复与死代码 | widgets/product_page.py:135-158 与 368-395 | 分类下拉加载逻辑（`_reload_primary`/`_reload_secondary`/`_on_primary_changed`/`_set_category`）在 ProductPage 和 ProductDialog 各写一套近似代码 | 改分类加载逻辑要改两处，易产生不一致 | 抽成一个可复用的小部件 `CategoryComboGroup` 或辅助函数，两处共用 |
| 4 | 中 | 重复与死代码 | 全仓库配色 | 配色常量两套真相：ui_kit.py 定义了 `ACCENT`/`SUCCESS`/`DANGER` 等设计变量，但 main_window.py 的 STYLE QSS、snake_game.py（重新定义 ACCENT/TEXT/TEXT_2）、product_page.py（`LOW_BG` 重复 `DANGER_SOFT`）、record_page.py（`TYPE_COLOR` 重复 SUCCESS/DANGER/WARN）都各自硬编码同一批 hex | 改一次主题色要搜全仓库改 N 处，极易漏改导致界面不统一 | 让 QSS 和 Python 共用一套颜色常量（用 Python 常量拼 QSS 字符串），其余文件 import 而非重定义 |
| 5 | 中 | 可维护性 | widgets/main_window.py:30-155 | 约 125 行 QSS 样式表内嵌在 main_window.py | 主窗口文件既管布局又管样式，读起来累；改样式要翻到底 | 独立成 `theme.py`（或 `style.py`），只放 `STYLE` 常量，main_window import 它 |
| 6 | 中 | 测试覆盖 | 全仓库 | 项目没有任何测试文件、没有 pytest/unittest 配置 | 库存计算、分类锁定、旧库迁移这些核心逻辑一旦改坏，只能靠肉眼发现，回归风险高 | 先补 3 个最关键的测试（见下方「优先补测」），不必一次补全 |
| 7 | 低 | 死代码 | widgets/ui_kit.py:47 | `add_soft_shadow` 定义后全仓库无人调用 | 死代码，留着误导读者以为卡片有投影 | 要么在卡片上真正用上，要么删除 |
| 8 | 低 | 错误可靠性 | database.py:322-360 | `adjust_stock` 无 try/finally 保证连接关闭；且 db 层对 `in`/`adjust` 不校验 `qty >= 0`（只有 `out` 校验 `after<0`） | 若流水 INSERT 失败，库存 UPDATE 已执行但未提交、连接不关（靠 GC 兜底）；直接以负数调 `in` 会静默减库存 | UI 层 spinbox 已挡负值，风险低；建议 db 层补 `if qty < 0: raise` 统一防御，并加 try/finally 关连接 |
| 9 | 低 | 错误可靠性 | export.py:41 | `wb.save(path)` 无异常处理 | 磁盘满 / 无写权限时异常直接冒出，界面无友好提示 | 包一层 try/except，失败弹「导出失败，请检查磁盘/文件占用」 |
| 10 | 低 | 错误可靠性 | widgets/ui_kit.py:272 | `ModernCombo.showPopup` 里 `except Exception: pass` 吞掉异常 | 仅影响隐藏滚动箭头的小功能，危害小；但吞掉异常不利于排查 | 至少 `except Exception` 时写一行日志或注释说明可忽略原因 |
| 11 | 低 | 可维护性 | 多处 | 短变量名 `h`/`fl`/`tl`/`iv`/`sv`/`lb`/`rb`/`nm`/`ic` 在长 UI 函数里大量出现 | 技术小白读代码时难以判断这些是布局还是控件 | 改成 `h_layout`/`filter_layout` 等见名知义的名字（Qt 社区惯例是用短名，可选） |
| 12 | 低 | 可维护性 | 多处 | 魔法数字未命名：连点间隔 `0.9`、蛇速 `150/70/3`、闪烁 `1100`、环形图洞 `0.55`、坐标轴系数 `1.15`、标签阈值 `6`、spinbox 上限 `1e9` | 调这些参数时要猜含义，改起来易错 | 抽成模块顶部带名字的常量（如 `CLICK_INTERVAL=0.9`、`SNAKE_BASE_MS=150`） |
| 13 | 低 | 重复与死代码 | widgets/main_window.py:159-262 等 | 超长函数：`MainWindow.__init__` 86 行、`ProductPage._build_ui` 81 行、`SnakeCanvas.paintEvent` 70 行 | 单个函数过长，可读性下降 | 把「建侧边栏」「建内容区」等拆成独立小方法 |
| 14 | 提示 | 错误可靠性 | database.py | SQLite 未设 `journal_mode=WAL`、未显式设 `busy_timeout`；双击多开 exe 时两个进程可同时写库 | 单机自用概率低，sqlite3 默认 5 秒重试能兜底；极端情况下偶发「database is locked」 | 在 `get_conn` 里加 `PRAGMA busy_timeout = 3000`（3 秒重试），可选 |
| 15 | 提示 | 错误可靠性 | widgets/record_page.py:100 | 流水页搜索用 Python `in` 内存过滤且区分大小写，与产品页 SQL `LIKE`（不区分大小写）行为不一致 | 用户体验不一致，搜索「CPU」和「cpu」结果不同 | 统一改成忽略大小写（`.lower()`）或都走 SQL |
| 16 | 提示 | 可维护性 | requirements.txt | `PySide6>=6.6`、`openpyxl>=3.1` 用 `>=` 不锁版本 | 换环境重装可能装到行为有差异的新版本 | 需要稳定复现时改成 `==` 锁定当前验证版本 |

## 优先修复建议（最多 5 条）

1. **补 3 个关键自动化测试**（见下）——这是当前最大短板，没有测试，后续任何改动都只能靠肉眼回归。
2. **旧库迁移前自动备份**（database.py:95-101）——涉及真实数据，最值得先加保护。
3. **配色常量统一成一套真相**（ui_kit.py 设计变量 + 各文件 import）——否则改一次主题色要满仓库找 hex，必漏。
4. **抽掉两处重复**（`_make_card` 与分类下拉加载逻辑）——避免改一处漏一处。
5. **独立出 theme.py**（main_window.py 的 125 行 QSS）——降低主窗口文件复杂度。

## 测试覆盖情况（专项说明）

- **现状确认**：项目**没有任何测试文件、没有测试框架**（`rg pytest|unittest|def test_` 全空，`git ls-files` 无 test 相关文件）。此项**已查清**，结论是「无自动化测试」。
- 已有的只是 CLAUDE.md 里记录的一次性手工验证（`py_compile` 语法通过、离屏冒烟测试 CRUD/出入库/统计、旧库升级、锁定、动画渲染、exe 启动），这些是「做过一遍」的验证，不是可反复自动运行的回归测试。
- 关键逻辑（需测试才能放心改）与覆盖对照：

| 关键逻辑 | 自动化测试 | 手工验证记录（CLAUDE.md） | 覆盖情况 |
| --- | --- | --- | --- |
| 库存增减不为负、出库超库存被拒 | 无 | 有（离屏冒烟测过出入库） | 仅手工一次 |
| `adjust` 直接设定库存值 | 无 | 有 | 仅手工一次 |
| 流水 stock_before/after 衔接正确 | 无 | 有 | 仅手工一次 |
| 自带分类锁定（改名/删除被拒） | 无 | 有（锁定测试） | 仅手工一次 |
| 删除分类后产品变「未分类」、流水保留 | 无 | 未明确记录 | **未覆盖** |
| 旧库迁移（37 分类标记自带、数据不丢） | 无 | 有（旧库升级测试） | 仅手工一次 |
| Excel 导出内容正确 | 无 | 未明确记录 | **未覆盖** |
| 统计数字计算正确 | 无 | 有（统计测试） | 仅手工一次 |

- **优先补测清单（按出事后果排序，建议先补 3 个）**：
  1. `adjust_stock` 的三种操作 + 出库超库存抛错 + 流水 stock_before/after 衔接（数据正确性核心，错了会记错账）。
  2. 自带分类锁定：`rename_category` / `delete_category` 对 `is_builtin=1` 抛 `BuiltinLockedError`，自带大类下可加自建小类。
  3. 删除分类后的产品归属（变「未分类」且产品不丢）＋ 旧库迁移（ALTER 后分类正确标记、原数据不丢）。

  以上 1~3 最值得先补；其余（Excel 内容、统计数字、删除产品后流水保留）可后续再补。**不建议一次补全**，先补前 3 个见效最快。

## 说明

本次为只读检查，未修改任何代码或数据。所有问题是否修复、按什么优先级修，由用户拍板；三份报告均未纳入 git，是否提交由用户决定。
