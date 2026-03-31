# refactor_agent/context.py

from dataclasses import dataclass, field
from typing import Literal, Tuple


StageType = Literal["analysis", "planning", "execution", "review"]
ModeType = Literal["plan_only", "patch_preview", "apply_changes"]


@dataclass
class RuntimeBudget:
    """
    记录一次 agent 运行过程中的工具调用预算。
    """
    file_reads: int = 0
    searches: int = 0
    writes: int = 0


@dataclass
class RefactorContext:
    """
    传给 Agents SDK 的运行上下文。

    说明：
    - repo_root: 目标仓库根目录
    - analyze_only: True 时禁止真实写文件
    - stage: 当前所处阶段
    - mode: 当前运行模式
    - include_exts: 允许搜索/读取的源码文件后缀
    - exclude_dirs: 遍历时跳过的目录
    - 各种 max_*: 工具预算与限制
    """
    repo_root: str

    analyze_only: bool = True
    stage: StageType = "analysis"
    mode: ModeType = "plan_only"

    include_exts: Tuple[str, ...] = (".py",)
    exclude_dirs: Tuple[str, ...] = (
        ".git",
        ".idea",
        ".vscode",
        "__pycache__",
        "venv",
        ".venv",
        "node_modules",
        "dist",
        "build",
        ".pytest_cache",
        ".mypy_cache",
    )

    # 读取与显示限制
    max_file_chars: int = 12000
    max_depth: int = 4
    max_files_per_search: int = 200
    max_read_lines: int = 250

    # 运行预算
    max_write_files_per_run: int = 3
    max_total_file_reads: int = 20
    max_total_searches: int = 10

    budget: RuntimeBudget = field(default_factory=RuntimeBudget)