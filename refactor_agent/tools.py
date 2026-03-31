# refactor_agent/tools.py

import fnmatch
import os
import subprocess
from pathlib import Path
from typing import List

from agents import RunContextWrapper, function_tool

from .context import RefactorContext


def _safe_path(repo_root: str, rel_path: str) -> Path:
    """
    将相对路径限制在仓库根目录内，防止越界访问。
    """
    root = Path(repo_root).resolve()
    target = (root / rel_path).resolve()

    if target != root and root not in target.parents:
        raise ValueError(f"Path escapes repo root: {rel_path}")

    return target


def reset_budget(ctx: RefactorContext) -> None:
    """
    重置一次运行中的预算计数。
    """
    ctx.budget.file_reads = 0
    ctx.budget.searches = 0
    ctx.budget.writes = 0


def _is_excluded_dir(name: str, excluded: tuple) -> bool:
    return name in excluded


def _iter_source_files(ctx: RefactorContext):
    """
    遍历仓库内允许搜索的源文件。
    """
    root = Path(ctx.repo_root)

    for cur_root, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not _is_excluded_dir(d, ctx.exclude_dirs)]

        for file_name in files:
            p = Path(cur_root) / file_name
            if p.suffix in ctx.include_exts:
                yield p


@function_tool
def list_project_tree(
    wrapper: RunContextWrapper[RefactorContext],
    max_depth: int = None,
) -> str:
    """
    列出项目目录树，用于理解整体结构。
    """
    ctx = wrapper.context
    root = Path(ctx.repo_root).resolve()
    depth_limit = ctx.max_depth if max_depth is None else min(max_depth, ctx.max_depth)

    lines: List[str] = []

    def walk(current: Path, depth: int) -> None:
        if depth > depth_limit:
            return

        try:
            items = sorted(
                current.iterdir(),
                key=lambda x: (x.is_file(), x.name.lower())
            )
        except Exception as e:
            lines.append(f"{'  ' * depth}[ERROR] {current.name}: {e}")
            return

        for item in items:
            if item.name in ctx.exclude_dirs:
                continue

            rel = item.relative_to(root)
            prefix = "  " * depth

            if item.is_dir():
                lines.append(f"{prefix}{rel}/")
                walk(item, depth + 1)
            else:
                lines.append(f"{prefix}{rel}")

    walk(root, 0)

    if not lines:
        return "(empty tree)"

    return "\n".join(lines[:2000])


@function_tool
def find_files(
    wrapper: RunContextWrapper[RefactorContext],
    pattern: str = "*.py",
) -> str:
    """
    按文件名模式搜索文件，例如：
    - *.py
    - *main*.py
    - *panel*.py
    """
    ctx = wrapper.context

    if ctx.budget.searches >= ctx.max_total_searches:
        return "Search blocked: search budget exceeded."

    root = Path(ctx.repo_root).resolve()
    results: List[str] = []

    for cur_root, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ctx.exclude_dirs]

        for file_name in files:
            if fnmatch.fnmatch(file_name, pattern):
                p = Path(cur_root) / file_name
                results.append(str(p.relative_to(root)))

                if len(results) >= ctx.max_files_per_search:
                    ctx.budget.searches += 1
                    return "\n".join(results)

    ctx.budget.searches += 1
    return "\n".join(results) if results else "No matching files found."


@function_tool
def search_code(
    wrapper: RunContextWrapper[RefactorContext],
    keyword: str,
) -> str:
    """
    在源码中搜索关键字，帮助定位调用链、重复逻辑或关键函数。
    """
    ctx = wrapper.context

    if ctx.budget.searches >= ctx.max_total_searches:
        return "Search blocked: search budget exceeded."

    root = Path(ctx.repo_root).resolve()
    hits: List[str] = []

    for p in _iter_source_files(ctx):
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        for line_no, line in enumerate(text.splitlines(), start=1):
            if keyword in line:
                rel = p.relative_to(root)
                hits.append(f"{rel}:{line_no}: {line.strip()}")

                if len(hits) >= ctx.max_files_per_search:
                    ctx.budget.searches += 1
                    return "\n".join(hits)

    ctx.budget.searches += 1
    return "\n".join(hits) if hits else "No matches found."


@function_tool
def read_file(
    wrapper: RunContextWrapper[RefactorContext],
    path: str,
    start_line: int = 1,
    end_line: int = 250,
) -> str:
    """
    读取指定文件的部分内容。
    """
    ctx = wrapper.context

    if ctx.budget.file_reads >= ctx.max_total_file_reads:
        return "Read blocked: file read budget exceeded."

    if start_line < 1:
        start_line = 1

    max_span = ctx.max_read_lines
    if end_line < start_line:
        end_line = start_line

    if end_line - start_line + 1 > max_span:
        end_line = start_line + max_span - 1

    try:
        p = _safe_path(ctx.repo_root, path)
    except ValueError as e:
        return f"Read blocked: {e}"

    if not p.exists():
        return f"File not found: {path}"

    if not p.is_file():
        return f"Not a file: {path}"

    try:
        text = p.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        return f"Failed to read file: {e}"

    lines = text.splitlines()
    if not lines:
        ctx.budget.file_reads += 1
        return "(empty file)"

    start = max(1, start_line)
    end = min(len(lines), end_line)

    selected = lines[start - 1:end]
    rendered = "\n".join(
        f"{idx}: {line}" for idx, line in enumerate(selected, start=start)
    )

    if len(rendered) > ctx.max_file_chars:
        rendered = rendered[:ctx.max_file_chars] + "\n...[truncated]"

    ctx.budget.file_reads += 1
    return rendered


@function_tool
def write_file(
    wrapper: RunContextWrapper[RefactorContext],
    path: str,
    content: str,
) -> str:
    """
    写入文件。
    仅在 execution 阶段 + apply_changes 模式 + analyze_only=False 时允许。
    """
    ctx = wrapper.context

    if ctx.stage != "execution":
        return f"Write blocked: current stage is '{ctx.stage}', not 'execution'."

    if ctx.mode != "apply_changes":
        return f"Write blocked: current mode is '{ctx.mode}', not 'apply_changes'."

    if ctx.analyze_only:
        return "Write blocked: analyze_only=True"

    if ctx.budget.writes >= ctx.max_write_files_per_run:
        return "Write blocked: write budget exceeded."

    try:
        p = _safe_path(ctx.repo_root, path)
    except ValueError as e:
        return f"Write blocked: {e}"

    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    except Exception as e:
        return f"Failed to write file: {e}"

    ctx.budget.writes += 1
    return f"Wrote file: {path}"


@function_tool
def run_pytest(
    wrapper: RunContextWrapper[RefactorContext],
    extra_args: str = "-q",
) -> str:
    """
    在仓库根目录下运行 pytest，用于回归验证。
    """
    ctx = wrapper.context
    root = Path(ctx.repo_root).resolve()

    if not root.exists():
        return f"Repo root does not exist: {ctx.repo_root}"

    try:
        result = subprocess.run(
            f"pytest {extra_args}",
            cwd=str(root),
            shell=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return "pytest execution timed out after 120 seconds."
    except Exception as e:
        return f"pytest failed to execute: {e}"

    output = (
        f"[returncode={result.returncode}]\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )

    if len(output) > 12000:
        output = output[:12000] + "\n...[truncated]"

    return output