# -*- coding: utf-8 -*-
"""统计每个函数的注释密度，给 comments-check 技能用。

口径（和 SKILL.md 保持一致）：
- 「注释」= 函数范围内独立的注释行 + 行尾注释（每段计 1 次）。
- 「代码」= 函数范围内含实际代码的行（行尾带注释的行算代码行，不重复计入注释）。
- docstring（函数开头的三引号说明）视为说明性文字，既不算代码也不算注释。
- 密度 = 注释 / (注释 + 代码)，目标约 30%（即「10 行里 3 行注释」）。

输出 markdown 表格，直接可贴进审计报告；最后一行是汇总。

用法（在项目根目录执行）：
    python .claude/skills/comments-check/scan.py                    # 扫仓库里所有 .py
    python .claude/skills/comments-check/scan.py widgets/main_window.py  # 只扫指定文件
"""
import ast
import io
import subprocess
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# 低于这个比例、且函数体超过 THIN_CODE_LINES 行，就标成「偏少」
TARGET = 0.30
WARN = 0.25
# 代码不超过这么多行的小函数，只要求「有说明」，不卡密度
THIN_CODE_LINES = 5

SKIP_DIRS = {"build", "dist", "tools", "data", "__pycache__", ".git", ".claude"}


def repo_python_files():
    try:
        out = subprocess.run(
            ["git", "ls-files", "*.py"], cwd=ROOT,
            capture_output=True, text=True, check=True,
        ).stdout
        files = [ROOT / line.strip() for line in out.splitlines() if line.strip()]
        if files:
            return files
    except (OSError, subprocess.SubprocessError):
        pass
    # 没有 git 时退化为遍历目录
    return sorted(
        p for p in ROOT.rglob("*.py")
        if not SKIP_DIRS & set(p.relative_to(ROOT).parts)
    )


def analyze_file(path: Path):
    """返回 [(函数名, 起始行, 代码行数, 注释数, 是否有说明, 问题标签)]。"""
    src = path.read_text(encoding="utf-8")
    lines = src.splitlines()
    tree = ast.parse(src)

    code_rows = set()
    comment_tokens = []  # 注释 token 的起始行
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT:
                comment_tokens.append(tok.start[0])
            elif tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
                                  tokenize.DEDENT, tokenize.ENCODING,
                                  tokenize.ENDMARKER):
                code_rows.add(tok.start[0])
    except tokenize.TokenError:
        pass

    results = []

    def visit(node, prefix=""):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = f"{prefix}{child.name}"
                start = min([child.lineno] + [d.lineno for d in child.decorator_list])
                end = child.end_lineno or child.lineno

                doc_rows = set()
                if ast.get_docstring(child, clean=False) is not None and child.body:
                    first = child.body[0]
                    doc_rows = set(range(first.lineno, (first.end_lineno or first.lineno) + 1))

                span_code = len([r for r in code_rows if start <= r <= end and r not in doc_rows])
                span_comments = len([r for r in comment_tokens
                                     if start <= r <= end and r not in doc_rows])
                has_doc = bool(ast.get_docstring(child, clean=False))
                has_above_comment = start > 1 and (
                    lines[start - 2].strip().startswith("#")
                    or lines[start - 2].strip().startswith('"""')
                )
                explained = has_doc or has_above_comment or span_comments > 0

                total = span_code + span_comments
                ratio = span_comments / total if total else 0.0
                tags = []
                if not explained:
                    tags.append("缺说明")
                if span_code > THIN_CODE_LINES and ratio < WARN:
                    tags.append("密度偏少")
                elif span_code > THIN_CODE_LINES and ratio < TARGET:
                    tags.append("略低于目标")
                results.append(
                    (name, start, span_code, span_comments, explained, ratio, tags)
                )
                visit(child, prefix=f"{child.name}.")
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix=f"{child.name}.")

    visit(tree)
    return results


def main():
    args = sys.argv[1:]
    if args:
        files = [Path(a) if Path(a).is_absolute() else ROOT / a for a in args]
    else:
        files = repo_python_files()

    print("| 文件 | 函数 | 行 | 代码行 | 注释 | 密度 | 说明 | 标签 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    total_funcs = total_missing = total_low = 0
    for path in files:
        if not path.exists() or path.suffix != ".py":
            continue
        rel = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)
        try:
            rows = analyze_file(path)
        except (SyntaxError, UnicodeDecodeError) as exc:
            print(f"| {rel} | 解析失败：{exc} | - | - | - | - | - | - |")
            continue
        for name, start, code_n, comment_n, explained, ratio, tags in rows:
            total_funcs += 1
            if not explained:
                total_missing += 1
            if "密度偏少" in tags:
                total_low += 1
            print(f"| {rel} | {name} | {start} | {code_n} | {comment_n} | "
                  f"{ratio:.0%} | {'有' if explained else '**无**'} | "
                  f"{'、'.join(tags) or '正常'} |")

    print()
    print(f"合计：函数 {total_funcs} 个；缺说明 {total_missing} 个；"
          f"代码超过 {THIN_CODE_LINES} 行且注释密度 < {WARN:.0%} 的 {total_low} 个。")
    print(f"口径：目标密度 {TARGET:.0%}，低于 {WARN:.0%} 记为偏少；"
          f"代码不超过 {THIN_CODE_LINES} 行的小函数只要求有说明。")


if __name__ == "__main__":
    main()
