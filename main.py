import asyncio
from pprint import pprint
from openai import AsyncOpenAI
import os
from agents import set_default_openai_client, set_tracing_disabled
BASE_URL = os.getenv("LLM_BASE_URL")
API_KEY = os.getenv("LLM_API_KEY")

if not BASE_URL:
    raise RuntimeError("未设置环境变量 LLM_BASE_URL")
if not API_KEY:
    raise RuntimeError("未设置环境变量 LLM_API_KEY")

client = AsyncOpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
)
set_default_openai_client(client)
set_tracing_disabled(True)

from refactor_agent.context import RefactorContext
from refactor_agent.pipeline import (
    run_structure_analysis,
    run_refactor_planning,
    run_patch_preview,
    run_review,
    run_apply_changes,
)

async def main():
    ctx = RefactorContext(
        repo_root=r"F:/refactor_test_project",
        analyze_only=True,
        stage="analysis",
        mode="plan_only",
        include_exts=(".py",),
    )
    DO_APPLY = True

    analysis_request = """
    请先分析这个项目的结构。
    重点识别：
    1. 主入口、主窗口、页面切换关系
    2. GUI 层、业务层、计算层、数据层是否混在一起
    3. 哪些文件/类/函数最适合作为首轮重构切入点
    4. 哪些地方存在高耦合、职责过重、重复逻辑、难测试的问题
    当前阶段不要改代码。
    """

    planning_request = """
    请基于结构分析结果，制定首轮重构计划。
    要求：
    1. 只选一个最值得切入的目标
    2. 优先降低 GUI 与业务逻辑耦合
    3. 优先保留现有界面行为不变
    4. 优先选择低风险、小步、可验证的重构
    """

    patch_preview_request = """
    请根据首轮重构计划，给出 patch preview。
    要求：
    1. 只预览本轮最关键的小步改动
    2. 不要真正写文件
    3. 说明将修改哪些文件
    4. 说明会提取哪些函数/类/模块
    """

    review_request = """
    请严格审查这次重构预览是否合理。
    重点关注：
    1. 是否真的降低了 GUI 与业务逻辑耦合
    2. 是否只是机械搬运代码
    3. 是否可能破坏启动流程、页面切换、导入保存、计算逻辑
    """
    apply_request = """
    请根据首轮重构计划真实修改代码。
    要求：
    1. 只修改计划范围内文件
    2. 优先做小步、低风险重构
    3. 保持现有外部行为不变
    4. 修改后输出已修改文件、改动摘要和风险点
    """

    print("==== STRUCTURE ANALYSIS ====")
    structure_report = await run_structure_analysis(ctx, analysis_request)
    pprint(structure_report.model_dump())

    print("\n==== REFACTOR PLANNING ====")
    refactor_plan = await run_refactor_planning(ctx, structure_report, planning_request)
    pprint(refactor_plan.model_dump())

    if DO_APPLY:
        print("\n==== APPLY CHANGES ====")
        apply_summary = await run_apply_changes(ctx, refactor_plan, apply_request)
        print(apply_summary)

        print("\n==== REVIEW ====")
        review_report = await run_review(ctx, refactor_plan, str(apply_summary), review_request)
        pprint(review_report.model_dump())
    else:
        print("\n==== PATCH PREVIEW ====")
        patch_preview = await run_patch_preview(ctx, refactor_plan, patch_preview_request)
        print(patch_preview)

        print("\n==== REVIEW ====")
        review_report = await run_review(ctx, refactor_plan, str(patch_preview), review_request)
        pprint(review_report.model_dump())


if __name__ == "__main__":
    asyncio.run(main())