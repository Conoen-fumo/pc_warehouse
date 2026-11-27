---
name: run-app
description: 启动「电脑零件仓库」源码版做预览/测试（用真实数据的副本、后台运行、自动确认窗口出现）；也可用来关掉正在运行的预览。用户说 /run-app、"跑一下"、"启动程序看看"、要验证界面改动时使用。
---

# 运行本项目做预览

## 一条命令搞定

在项目根目录（`e:\python\pc_warehouse`）执行：

```bash
python .claude/skills/run-app/launch.py
```

脚本会自动完成：关掉上一轮预览 → 把 `dist/data/inventory.db`（真实数据）复制到
`data/inventory.db` → 后台启动 `python main.py`（不弹额外控制台窗口）→ 最多等 12 秒
确认窗口出现 → 打印进程号和关闭方法。

## 变体

| 目的 | 命令 |
| --- | --- |
| 常规预览（真实数据副本） | `python .claude/skills/run-app/launch.py` |
| 空白测试数据（删掉副本重新建默认分类） | `python .claude/skills/run-app/launch.py --empty` |
| 沿用上次预览的数据，不覆盖 | `python .claude/skills/run-app/launch.py --keep` |
| 关掉正在运行的预览 | `python .claude/skills/run-app/launch.py --stop` |

## 数据安全（别搞错）

- 源码启动读的是 **`data/inventory.db`**；你的真实数据在 **`dist/data/inventory.db`**。
  这是两个不同的文件，启动 exe 用的是后者。
- 预览时改数据、删产品，只影响 `data/` 下的副本；真实库分毫不动。
- 想刷新成最新真实数据：再跑一次不带参数的脚本即可（会重新复制覆盖）。
- `data/`、`dist/` 都在 `.gitignore` 里，这些数据库不会进版本库。

## 测试数据

`data/inventory.db` 里已经灌过一批主流电脑零件的测试数据（94 个产品、约 320 条流水，
由 `.claude/tools/seed_test_data.py` 生成，产品明细记在 `data/test_data_ids.json`）。

- **灌数据之后要用 `--keep` 启动**，否则默认模式会用真实库覆盖 `data/inventory.db`，
  测试数据就没了。
- 想清掉测试数据：`python .claude/tools/seed_test_data.py --clean`（只删它自己灌的那些，
  真实的产品不会动）；想重新灌：clean 之后再跑一次 seed。

## 失败排查

- 脚本打印「启动失败」或「没检测到窗口」时，读 `data/preview.log` 尾部，
  把完整报错贴给用户（用户是技术小白，要翻译成人话）。
- 如果是「数据库被占用 / database is locked」：多半是另一个预览或 exe 还开着，
  先 `--stop`，必要时让用户关掉 exe 再试。
- 改完代码要重新看效果：直接再跑一次脚本即可，不用手动关窗口。

## 给 Claude 的汇报要求

用户是技术小白。启动成功时用大白话说清楚三件事：程序已经开着（PID 多少）、
这次用的是真实数据的副本（随便点随便改不伤真实数据）、怎么关掉。
启动失败时把报错原文贴出来，并用一句话解释大概是什么问题。
