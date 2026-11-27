# 安全审计报告 · 2026-11-27

- 审计范围：git 跟踪的全部业务源码（根目录 database.py / export.py / icons.py / main.py / utils.py + widgets/ 下 8 个 .py，共 13 个非空 .py + start.bat + requirements.txt + .gitignore）；当前分支 feature/snake-game，commit 8790670
- 审计方式：人工静态审读 + 正则扫描 + git 历史核查；未运行程序、未发起网络请求、未做动态利用测试
- 结论：**未发现严重或高危问题，可以放心使用。有 3 个低危和 4 条提示，均不涉及数据泄露或可被利用的漏洞。**

## 威胁模型

单机、单用户、不联网的桌面程序：没有服务器、没有登录、没有对外接口。因此 CSRF、越权、传输加密等 Web 问题不适用，本报告不涉及。

## 问题清单

| # | 级别 | 类别 | 位置 | 问题 | 影响 | 修法 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 低 | 通配符注入 | database.py:301 | 搜索关键词拼进 `LIKE ?` 时未转义 `%` `_`，`like = f"%{search}%"` | 用户输入 `%` 或 `_` 会被当成通配符，搜索"100%"会命中所有以 100 开头的结果，结果不精确 | 把 `%` `_` 各转义为 `\%` `\_`，并配合 `ESCAPE '\'`；或改成 `instr(name, ?) > 0` |
| 2 | 低 | 富文本注入 | widgets/category_page.py:31 | 分类名通过 `QLabel(name)` 显示，QLabel 默认自动识别 HTML | 用户给分类起名带 `<b>` 等标签会改变显示样式（仅外观，无数据危害，且是用户自己输入） | 用 `label.setTextFormat(Qt.PlainText)` 或在构造后 `setText` 时指定纯文本 |
| 3 | 低 | Excel 公式注入 | export.py:25 | 导出时产品名/型号/备注原样写入单元格，未处理 `=` `+` `-` `@` 开头 | 若这些字段以 `=` `+` `-` `@` 开头，Excel/WPS 打开时可能当公式执行（数据是用户自己的，危害低） | 对字符串列首字符为 `=` `+` `-` `@` 时前置 `'`（单引号强制文本） |
| 4 | 提示 | 代码签名 | 无 | 打包的 exe 无数字签名 | 首次运行会被 Windows SmartScreen 拦一下，属正常现象，不是安全漏洞 | 如需彻底消除，购买代码签名证书，非必须 |
| 5 | 提示 | 依赖版本 | requirements.txt | 用 `PySide6>=6.6`、`openpyxl>=3.1` 不锁具体版本 | 将来重装环境可能装到行为有差异的新版本（本程序不联网不加载外部文件，风险低） | 需要复现稳定环境时可改成 `==` 锁定当前已验证版本 |
| 6 | 提示 | 数据库文件权限 | data/inventory.db | 数据库明文放在程序目录，无额外权限控制 | 单机自用可接受；若电脑有多个账户，别的账户理论上可读到你的库存数据 | 一般无需处理；介意可在文档里提示不要放在共享目录 |

## 已确认没问题的地方

- **SQL 注入**：database.py 全部 SQL 用 `?` 参数化；`get_products` / `get_transactions` 的动态拼串只有固定 SQL 片段 + 参数列表，用户输入只进参数，不进语句；`ORDER BY` 全部写死。未发现注入点。
- **命令注入 / 代码执行**：未使用 `os.system` / `subprocess` / `shell=True` / `eval` / `exec` / `pickle` / `yaml`。代码里的 `exec()` 全部是 Qt 的 `QDialog.exec()` 和 `app.exec()`（打开对话框 / 事件循环），不是 Python 代码执行。
- **敏感信息**：全仓库及 git 历史（`git log -p -S password/secret`）未发现密码、密钥、令牌、私钥；`_secret_clicks` 只是彩蛋入口的点击计时变量，不是密钥。
- **git 跟踪**：`git ls-files` 确认 data/、dist/、build/、tools/、*.db、*.db.bak、*.spec、.env、*.pem、*.key 均未入库；git 历史中也没有提交过数据库文件。
- **配置文件**：start.bat 仅 `python main.py`，无写死账号密码；.gitignore 已完整排除 `data/`、`dist/`、`dist/data/`、`*.db`、`*.db.bak`、`build/`、`*.spec`、`tools/`。
- **外键与删除保护**：`get_conn` 开了 `PRAGMA foreign_keys = ON`；删除产品/分类在 UI 均有二次确认，删除一级分类会明确提示级联删除子类、产品变「未分类」的后果。
- **QSettings**：只存了贪吃蛇最高分（`QSettings("PcWarehouse","SnakeGame")` 的 `high_score`），无其它敏感值。
- **侧边栏富文本**：`main_window.py:279` 拼进 `<span>` 的是 `get_overview()` 返回的整数（`COUNT(*)`），不是用户输入，安全。

## 说明

本次为只读检查，未修改任何代码或数据。以上低危/提示项是否修复、按什么优先级修，由用户拍板。报告未纳入 git，是否提交由用户决定。
