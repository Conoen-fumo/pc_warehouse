# 项目文件说明书（jieshi.md）

> **这份文档是干什么的**：把项目里每一个文件、每一个文件夹逐个讲清楚——它是干什么的、
> 里面有什么、什么时候需要动它、动了会有什么后果。给完全不懂编程的人看，术语第一次出现时会解释。
>
> 最后更新：2026-11-27（对应版本 1.0.0）

---

## 一、这个项目是什么

一个在 Windows 上运行的**电脑零件库存管理**桌面程序：

- 记录有哪些电脑零件产品、每种还剩多少库存
- 入库 / 出库 / 手动调整库存，每一步都留下流水记录
- 两级分类（大类 + 小类），自带分类锁定不许改，自建分类随便改
- 低库存预警、统计图表、导出 Excel
- 隐藏彩蛋：连点侧边栏左下角数据卡片 3 次，打开贪吃蛇

**技术组成**（通俗版）：

| 技术 | 通俗解释 |
| --- | --- |
| Python | 编写这个程序的编程语言 |
| PySide6（Qt） | 负责画出窗口、按钮、表格、图表的界面库 |
| SQLite | 数据库；整个库存数据存在**一个文件**里（inventory.db），不需要装数据库软件 |
| openpyxl | 把表格数据写成 Excel 文件 |
| PyInstaller | 把 Python 代码和依赖打成**一个 exe**，别人电脑不用装 Python |
| Inno Setup | 把 exe 做成**带安装向导的安装包**（下一步、下一步、完成） |

---

## 二、目录总览

```
pc_warehouse/
├── main.py                 程序入口（双击运行/打包都从它开始）
├── database.py             数据层：建表、增删改查、库存计算、旧库升级备份
├── utils.py                小工具：数量格式化
├── export.py               导出 Excel 的公共函数
├── icons.py                分类的 Emoji 图标表
├── start.bat               双击就能运行源码版的批处理
├── requirements.txt        需要安装的第三方库清单
├── VERSION                 当前版本号（安装包用）
├── CLAUDE.md               给 AI 助手看的项目规则与进度记录
├── jieshi.md               本文档
├── .gitignore              哪些文件不放进 git 版本库
│
├── widgets/                所有界面代码（每个文件一个功能模块）
│   ├── __init__.py         空文件，只为让 Python 把 widgets 当"包"导入
│   ├── ui_kit.py           界面零件库：配色、卡片、无网格线表格、现代下拉框
│   ├── anim.py             动画工具：按钮回弹、淡入、数字滚动、表格逐行出现
│   ├── main_window.py      主窗口：左侧导航 + 页面容器 + 全局样式表（QSS）
│   ├── product_page.py     产品库存页 + 新增/编辑产品弹窗 + 入库出库弹窗
│   ├── record_page.py      出入库流水页（筛选、搜索、导出）
│   ├── category_page.py    分类管理页（两级分类、锁定、图标、数量徽章）
│   ├── stats_page.py       统计图表页（3 个概览卡片 + 柱状图 + 环形图 + 低库存表）
│   └── snake_game.py       隐藏彩蛋：贪吃蛇小游戏
│
├── tests/
│   └── test_database.py    自动化测试（5 个），改代码后一条命令验证核心逻辑
│
├── installer/
│   └── setup.iss           Inno Setup 安装包脚本（装到哪、快捷方式、注册表、升级）
│
├── .claude/                给 AI 助手用的工作区（不含业务代码）
│   ├── agents/
│   │   └── quality-engineer.md        质量检查员 subagent 配置
│   ├── skills/
│   │   ├── security-audit/SKILL.md    安全审计技能
│   │   ├── comments-check/            注释检查技能（SKILL.md + scan.py 统计脚本）
│   │   ├── run-app/                   启动预览技能（SKILL.md + launch.py）
│   │   └── build-installer/           打包技能（SKILL.md + build.py）
│   └── tools/
│       └── seed_test_data.py          往预览库灌测试数据（可一键撤销）
│
├── docs/                   检查报告（安全审计、注释检查、质量检查）
│
├── data/                   ★ 预览用的数据（可随便折腾，不是你的真实账本）
│   ├── inventory.db        预览数据库（真实数据的副本 + 94 个测试产品；
│   │                       不存在时由源码版自动创建）
│   ├── preview.log         预览程序日志
│   ├── .preview.pid        上次预览进程号
│   └── test_data_ids.json  测试产品清单（给撤销用）
│
├── dist/
│   ├── 电脑零件仓库.exe                    绿色版程序（双击即用）
│   ├── 电脑零件仓库-1.0.0-Setup.exe        正式安装包（发给别人用这个）
│   └── data/inventory.db   ★★ 你的真实库存数据（千万别删）
│       └── inventory.db.bak  旧的手工备份
│
├── tools/                  本机临时下载的 GitHub 命令行工具（可删）
└── build/                  PyInstaller 打包临时目录（可删，打包会自动重建）
```

---

## 三、根目录文件逐个说明

### main.py —— 程序入口（约 40 行）

**作用**：程序从这里"开机"。无论是双击 exe 还是命令行 `python main.py`，最终都跑这个文件。

**做了什么**：

1. 创建 Qt 的"应用对象"（所有窗口都挂在它下面），设置界面风格 Fusion、字体微软雅黑
2. 初始化数据库（第一次运行会建表、写入默认分类）
3. **权限保护**：如果程序被装在 `C:\Program Files` 这种没有写入权限的地方，会弹窗说人话
   「这个文件夹存不了数据，换个文件夹重装」，而不是一闪退
4. 创建并显示主窗口，进入事件循环（等待你点鼠标、敲键盘）

**什么时候动它**：基本不需要。除非要换程序图标、改启动时的全局字体。

### database.py —— 数据层（约 500 行）

**作用**：全项目的"账本管理员"。所有对数据库的读写都在这里，界面层不直接碰数据库。

**里面的三张表**：

| 表 | 存什么 | 关键字段 |
| --- | --- | --- |
| `categories` | 分类 | `parent_id`（指向父分类；空=一级大类）、`is_builtin`（1=自带分类，锁定） |
| `products` | 产品 | `name`、`model`、`category_id`、`unit`、`stock`（当前库存）、`min_stock`（最低库存，用于预警） |
| `transactions` | 出入库流水 | `type`（in 入库 / out 出库 / adjust 调整）、`quantity`、`stock_before`、`stock_after`、`created_at` |

**函数分组**：

- 初始化：`init_db()` 建表、写默认分类、升级旧库
- 分类：`get_primary_categories` / `get_secondary_categories` / `add_category` /
  `rename_category` / `delete_category`（自带分类会抛 `BuiltinLockedError`）
- 产品：`add_product` / `update_product` / `delete_product` / `get_products` / `get_product`
- 库存：`adjust_stock(pid, qty, operation="in"/"out"/"adjust")`——**核心中的核心**，
  负责算新库存、拒绝负库存、写流水
- 统计：`get_overview` / `get_stats_by_primary` / `get_stats_by_category` / `count_uncategorized`
- 升级保护（2026-11-27 新增）：
  - `_backup_before_migration()`：改表结构前先整库备份，文件名带时间戳
  - `_prune_backups()`：只保留最近 3 份备份
  - `_mark_builtin_existing()`：每次启动都按默认名单重新标记自带分类，
    防止「上次升级中途失败」导致分类失去锁定

**什么时候动它**：加新字段、改库存规则、加新的统计方式。**改完一定跑测试**。

### utils.py —— 小工具（13 行）

**作用**：`fmt_qty(数量)` 把数字变成好看的样子：`3.0` → `3`，`2.500` → `2.5`，最多保留 3 位小数。
表格里显示数量都靠它。

### export.py —— 导出 Excel（43 行）

**作用**：`export_to_excel(表头, 数据, 默认文件名, 父窗口)`。
弹出"另存为"对话框 → 用 openpyxl 写 .xlsx → 表头加粗、列宽自适应 → 提示保存路径。
产品页、流水页、统计页的"导出"按钮都调用它。

### icons.py —— 分类图标表（65 行）

**作用**：把分类名称映射成 Emoji：

- `PRIMARY_ICONS`：7 个一级大类的图标
- `SUB_ICONS`：约 30 个二级小类的图标
- `icon_for(名称, 是否大类)`：查不到就用默认图标（自建分类显示 📁 / 🏷️）

**什么时候动它**：想换某个分类的图标、或新增默认分类时配套加图标。
贪吃蛇里的"豆"也是从这张表里随机挑表情。

### start.bat —— 双击运行源码版（4 行）

**作用**：在 Windows 上双击它，等于在项目文件夹里执行 `python main.py`。
出错时窗口会停住（pause），方便看到报错。**打包后的 exe 不需要它。**

### requirements.txt —— 依赖清单

**作用**：列出运行必需的第三方库：`PySide6`（界面）、`openpyxl`（Excel）。
换电脑时执行 `python -m pip install -r requirements.txt` 一次装好。
注意：`pytest`（测试工具）和 `pyinstaller`（打包工具）是开发用的，没有列进来。

### VERSION —— 版本号

**作用**：一行文字，如 `1.0.0`。打包技能读它来决定安装包文件名和注册表里的版本号。
发新版就改这里。

### CLAUDE.md —— AI 助手的项目规则

**作用**：给 Claude（AI 助手）看的"项目说明书 + 协作规则 + 进度记录"。
内容包括：技术方案定案、界面风格决定、每次修了什么问题、版本管理规矩、彩蛋说明。
**它不参与程序运行**，删了程序照样跑，但以后 AI 接手会失去上下文。

### jieshi.md —— 本文档

**作用**：给人看的文件说明书（也就是你现在读的这份）。

### .gitignore —— 版本库排除清单

**作用**：告诉 git 哪些文件**不要**提交进版本库：

| 排除项 | 为什么 |
| --- | --- |
| `__pycache__/`、`*.pyc`、`.pytest_cache/` | Python 运行时缓存，自动生成 |
| `build/`、`dist/`、`*.spec` | 打包产物，体积大，需要时重新生成 |
| `data/`、`dist/data/`、`*.db`、`*.db.bak` | **你的真实数据**，绝不能进版本库 |
| `tools/` | 本机的临时工具 |
| `.claude/settings.local.json` | AI 助手的本机个人设置 |
| 编辑器临时文件 | .idea/.vscode/Thumbs.db 等 |

---

## 四、widgets/ —— 界面代码逐个说明

> 界面代码只负责"长什么样、点了以后调哪个函数"，真正的数据操作都调 `database.py`。

### widgets/__init__.py（0 行）

空文件。作用是告诉 Python「widgets 是一个包」，这样 `from widgets.main_window import ...` 才能用。

### widgets/ui_kit.py —— 界面零件库（约 290 行）★ 改配色先看这里

**作用**：把"现代软件长什么样"沉淀成可复用的零件，所有页面共用。

**内容**：

- **设计变量**：底色 `BG`、卡片白 `SURFACE`、边框 `BORDER`、主色靛蓝紫 `ACCENT`、
  成功绿 `SUCCESS`、危险红 `DANGER`、行高 `ROW_HEIGHT` 等
- `ModernTable`：**自己管理选中行**的表格。Qt 自带的选中会画黑边/灰线，
  所以关掉它自带的选中，改用 `_selected_row` 记录，委托按它画圆角浅紫高亮
- `ModernTableDelegate`：单元格绘制器。先铺白底盖住 Qt 的装饰线，再画圆角选中/悬停背景
- `_PopupItemDelegate` + `ModernCombo`：**现代下拉框**。QComboBox 的弹出层是独立窗口，
  主窗口样式传不进去，所以单独设置白底圆角、浅紫选中、隐藏多余滚动箭头
- `setup_table(table)`：一行调用把普通表格变成无网格线现代表格
- `add_soft_shadow()`：给控件加淡投影的函数（目前没有任何地方调用，属于备用/死代码）

**什么时候动它**：改全局配色、表格行高、圆角大小、下拉框样式。改这里会影响所有页面。

### widgets/anim.py —— 动画工具（128 行）

| 零件 | 效果 |
| --- | --- |
| `AnimatedButton` | 按下时文字轻微下沉，松开回弹（130ms） |
| `fade_in_widget(widget)` | 页面切换时淡入（180ms），结束自动移除特效避免拖慢 |
| `fade_in_window(widget)` | 弹窗淡入（160ms） |
| `count_up(label, 目标值)` | 统计数字从 0 滚到目标值（650ms） |
| `TableFiller` | 表格行逐行出现；超过 40 行就一次性填充，防止卡顿 |

### widgets/main_window.py —— 主窗口（约 290 行）★ 改整体风格看这里

**作用**：搭出软件的外壳。

- **左侧栏**：Logo「零件仓库」、4 个导航项（📦 产品库存 / 🧾 出入库流水 /
  🗂️ 分类管理 / 📊 统计图表）、底部数据小卡片（产品总数 / 低库存）
- **内容区**：用 `QStackedWidget` 装着 4 个页面，点导航就切换 + 淡入
- **全局样式表 STYLE**（约 125 行 QSS）：按钮、输入框、表格、滚动条、弹窗的样式都在这里
- **隐藏彩蛋入口**：底部小卡片连点 3 次（每次间隔 <0.9 秒）打开贪吃蛇
- `refresh_status()`：刷新左下角的产品总数和低库存数（低库存显示为红色）

**什么时候动它**：加新页面/导航项、改整体配色和按钮样式、改彩蛋触发方式。

### widgets/product_page.py —— 产品库存页（约 470 行，最大的文件）

**作用**：软件的主页面。

- **ProductPage**：顶部标题 + 筛选卡片（搜索、一级/二级分类、只看低库存）+ 表格卡片
  + 工具栏（↓ 入库 / ↑ 出库 / 调整库存 / 编辑 / 删除）+ 导出/新增
  - 低库存行会每 1.1 秒在浅红之间缓慢闪烁提醒
  - 表格无网格线、悬停高亮、选中圆角浅紫
- **ProductDialog**：新增/编辑产品弹窗（名称、型号、两级分类、单位、最低库存、备注）
- **StockDialog**：入库/出库/调整弹窗（选操作、填数量、备注），出库超过库存会被拒绝

**什么时候动它**：改产品列表列、改录入字段、改低库存闪烁效果。

### widgets/record_page.py —— 出入库流水页（143 行）

**作用**：展示每一次库存变动。

- 筛选卡片：类型下拉（全部/入库/出库/调整）+ 按产品名搜索
- 表格 7 列：时间、产品、类型（带颜色）、数量、变动前、变动后、备注
- 右上角「导出 Excel」
- 表格同样用 `ModernTable` + `TableFiller`（逐行出现）

### widgets/category_page.py —— 分类管理页（约 290 行）

**作用**：管理两级分类。

- 左右两张卡片：一级大类 / 二级小类
- 每一行是 `CategoryRow`：Emoji 图标 + 名称 +（自带的显示 🔒）+ 产品数量徽章
- 按钮：添加 / 重命名 / 删除。**自带分类的改名、删除按钮是灰的**，
  鼠标悬停会提示「系统自带分类已锁定」；自己建的分类完全自由
- 删除分类时，下面的产品不会消失，只会变成「未分类」

### widgets/stats_page.py —— 统计图表页（约 300 行）

**作用**：把数据可视化。

- 顶部 3 个概览卡片：产品总数、库存总量、低库存数（数字从 0 滚动上来）
- 柱状图：各一级大类的产品数量
- 环形图：各分类库存占比
- 底部低库存明细表 + 导出
- 图表入场有动画（QtCharts 自带的 SeriesAnimations）

### widgets/snake_game.py —— 贪吃蛇彩蛋（313 行）

**作用**：隐藏小游戏，不占侧边栏任何位置。

- 入口：连点左下角数据卡片 3 次（间隔 <0.9 秒）
- `SnakeCanvas`：20×20 格，经典规则（撞墙/撞自己结束、越吃越快），
  豆子表情从 `icons.py` 里随机挑；空格暂停、R 重开
- `SnakeGameDialog`：显示分数和最高分；最高分存在本机注册表
  （`QSettings("PcWarehouse","SnakeGame")` 的 `high_score`）

---

## 五、tests/ —— 自动化测试

### tests/test_database.py（194 行，5 个测试）

**作用**：改完代码后，用一条命令验证核心逻辑没被改坏。**只碰临时数据库**，不碰你的真实数据。

| 测试 | 验证什么 |
| --- | --- |
| 1 库存计算 | 入库/出库/直接调整数值正确；出库超库存被拒且库存不变；流水前后首尾衔接 |
| 2 分类锁定 | 自带分类改名/删除被拒；自建分类自由改删 |
| 3 删分类 | 产品变「未分类」、库存不丢 |
| 4 旧库升级 | 先备份 → 自带分类被标记 → 数据完好 → 重复启动不重复备份 |
| 5 升级中断 | 模拟标记没跑完，下次启动自动补标 |

**运行**：`python -m pytest tests -q`（需要先 `pip install pytest`）。
打包技能会自动跑这 5 个测试，不过就拒绝打包。

---

## 六、installer/ 与安装包

### installer/setup.iss —— 安装包脚本

**作用**：告诉 Inno Setup「安装包怎么装」。关键设置：

| 设置 | 含义 |
| --- | --- |
| `AppId` | 软件唯一编号（固定值）。**再装新版时靠它识别"这是同一个软件"，从而自动覆盖升级** |
| `PrivilegesRequired=lowest` | 不需要管理员权限，装到用户目录，程序才能往自己旁边写数据 |
| `DefaultDirName={localappdata}\Programs\电脑零件仓库` | 默认安装位置（可改成 D 盘等任意位置） |
| `OutputDir=..\dist` | 安装包输出到 `dist/` |
| `[Files]` | 把 `dist/电脑零件仓库.exe` 放进安装目录 |
| `[Icons]` | 开始菜单 + 可选桌面快捷方式 |
| `[Registry]` | 在 `HKCU\Software\电脑零件仓库` 登记版本号和安装位置（卸载自动清） |
| `[Run]` | 装完可勾选「立即运行」 |

**升级/卸载行为**：

- 装过旧版再运行新安装包 → 自动关掉旧程序、覆盖 exe、沿用上次目录，`data` 文件夹不动
- 卸载 → 只删安装包管理的文件，**`data` 文件夹保留**（防止手滑丢库存）

---

## 七、.claude/ —— AI 助手工作区（不影响程序运行）

这些是给 Claude 用的工具，全部可以删掉而不影响软件功能。

### .claude/agents/quality-engineer.md —— 质量检查员

配置了一个专职 subagent：预加载两个技能，能做六个维度的检查
（安全、注释、重复与死代码、错误处理与数据可靠性、可维护性、测试覆盖）。
权限被限制为只读源码 + 只能写 `docs/` 报告，碰不了业务代码。

### .claude/skills/ —— 四个技能

| 技能 | 一句话 | 内部文件 |
| --- | --- | --- |
| security-audit | 安全审计：密码泄露、SQL 注入、配置明文、其它隐患 | `SKILL.md`（检查清单） |
| comments-check | 注释检查：缺不缺、和代码对不对得上、小白能不能看懂 | `SKILL.md` + `scan.py`（统计每个函数的注释密度） |
| run-app | 启动源码版预览：真实数据副本、后台运行、自动确认窗口出现 | `SKILL.md` + `launch.py` |
| build-installer | 一键打包：测试 → exe → 安装包 | `SKILL.md` + `build.py` |

### .claude/tools/seed_test_data.py —— 灌测试数据

**作用**：往 **`data/inventory.db`（预览库）** 里灌 94 个主流电脑零件产品和约 320 条流水，
带低库存样例；真实库 `dist/data/inventory.db` 一行不动。

- 灌数据：`python .claude/tools/seed_test_data.py`
- 一键撤销：`python .claude/tools/seed_test_data.py --clean`
- 产品清单记录在 `data/test_data_ids.json`

---

## 八、docs/ —— 检查报告

| 文件 | 内容 |
| --- | --- |
| `security-audit-2026-11-27.md` | 安全审计：无严重/高危问题；3 个低危 + 3 条提示 |
| `comments-check-2026-11-27.md` | 注释检查：147 个函数里 98 个缺说明、103 个密度不达标 |
| `quality-review-2026-11-27.md` | 六维度总评 + Top 5 修复建议 |

报告**不包含**真实数据、密码、密钥；同一天重跑会覆盖。

---

## 九、data/ 和 dist/ —— 数据在哪，千万别搞错

> 这是全项目最重要的两个文件夹，理解错了可能丢数据。

| 位置 | 是什么 | 能不能删 | 谁能改 |
| --- | --- | --- | --- |
| `data/inventory.db` | **预览库**：真实数据的副本 + 94 个测试产品 | 能（重新启动源码版会重建/重新复制） | 随便折腾 |
| `dist/data/inventory.db` | **★★ 你的真实库存数据** | **绝对不能删** | 只能通过程序改 |
| `dist/data/inventory.db.bak` | 早前手工备份的旧库 | 确认没问题后可删 | — |
| `dist/电脑零件仓库.exe` | 绿色版程序 | 能，重新打包即得 | — |
| `dist/电脑零件仓库-1.0.0-Setup.exe` | 正式安装包 | 能，重新打包即得 | — |
| `data/preview.log` | 预览程序的日志（启动报错看它） | 能 | — |
| `data/test_data_ids.json` | 测试产品 id 清单（撤销测试数据用） | 灌了测试数据后别删 | — |

**重要规则**：

1. 真实数据只有一份，在 `dist/data/inventory.db`。装成安装包后，它变成
   安装目录下 `data/inventory.db`（比如 `C:\Users\你\AppData\Local\Programs\电脑零件仓库\data\`）。
2. 源码启动（`python main.py`）用的是 `data/`，**不是**真实库——预览随便玩。
3. 数据库升级前程序会自动备份成 `inventory.db.bak-时间戳`，只留最近 3 份。

---

## 十、常用命令速查

```bash
# 运行源码版（直接调数据库，会显示 data/inventory.db 的内容）
python main.py

# 启动预览（真实数据副本；加 --keep 保留上次数据，--empty 用空库，--stop 关闭）
python .claude/skills/run-app/launch.py

# 跑测试
python -m pytest tests -q

# 重新打包（安装包 + 绿色版）
python .claude/skills/build-installer/build.py

# 只打绿色版
python .claude/skills/build-installer/build.py --portable

# 灌 / 撤销测试数据
python .claude/tools/seed_test_data.py
python .claude/tools/seed_test_data.py --clean
```

---

## 十一、想改东西，去哪儿改？对照表

| 我想…… | 改这个文件 |
| --- | --- |
| 改整体配色、按钮、滚动条样式 | `widgets/main_window.py` 的 `STYLE` + `widgets/ui_kit.py` 的设计变量 |
| 改表格行高、圆角、选中颜色 | `widgets/ui_kit.py` |
| 加一个新页面 / 导航项 | `widgets/main_window.py`（导航列表）+ 在 `widgets/` 新建页面文件 |
| 改库存计算规则、加字段 | `database.py`，改完跑 `pytest` |
| 改默认分类名单 | `database.py` 的 `DEFAULT_CATEGORIES` + `icons.py` 补图标 |
| 改分类图标 | `icons.py` |
| 改动画时长/效果 | `widgets/anim.py` |
| 改产品页表格列、录入字段 | `widgets/product_page.py` |
| 改流水页筛选/列 | `widgets/record_page.py` |
| 改统计图表内容 | `widgets/stats_page.py` |
| 改贪吃蛇规则/速度 | `widgets/snake_game.py` |
| 改安装包名称、默认安装位置、快捷方式 | `installer/setup.iss` |
| 改版本号 | `VERSION` |
| 改依赖库 | `requirements.txt` |

---

## 十二、安全与数据须知（给用户的提醒）

1. **备份**：定期把 `dist/data/inventory.db`（或安装目录下的 `data/`）复制到 U 盘/网盘。
   这是你全部账本，程序本身丢了可以重装，数据丢了只能靠备份。
2. **不要手工改数据库文件**：用 Excel 或记事本打开 `.db` 会把它弄坏。
3. **分享 exe 时注意**：绿色版 exe 旁边的 `data` 文件夹如果一起打包发出去，
   你的库存数据会跟着被发走。发给别人只发 `Setup.exe` 安装包（安装包里没有数据）。
4. **装到有写入权限的位置**：安装时不要选 `C:\Program Files`，否则程序存不了数据。
   默认的用户目录、D 盘自建文件夹都可以。
5. **升级不会丢数据**：新安装包覆盖安装时只替换程序，`data` 里的库存原样保留。
6. **卸载不删数据**：卸载后安装目录里的 `data` 文件夹还在，需要的话提前拷走。
