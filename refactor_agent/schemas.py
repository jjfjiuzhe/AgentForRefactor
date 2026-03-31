# refactor_agent/schemas.py

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


# =========================
# Structure analysis schema
# =========================

class ModuleLayer(BaseModel):
    name: str = Field(description="模块、目录或子系统名称")
    layer: Literal["gui", "business", "algorithm", "data", "common", "unknown"] = Field(
        description="所属层次"
    )
    responsibility: str = Field(description="该模块主要职责")
    key_files: List[str] = Field(default_factory=list, description="代表性文件列表")
    dependency_notes: Optional[str] = Field(
        default=None,
        description="依赖关系、耦合情况或边界说明"
    )


class CallChainSummary(BaseModel):
    entry_file: str = Field(description="推测的主入口文件")
    main_flow: List[str] = Field(
        default_factory=list,
        description="核心调用链摘要，例如 main.py -> MainWindow -> DesignPage -> Service"
    )
    notes: Optional[str] = Field(
        default=None,
        description="对调用链的补充说明"
    )


class StructureIssue(BaseModel):
    title: str = Field(description="结构问题标题")
    severity: Literal["low", "medium", "high"] = Field(description="问题严重程度")
    category: Literal[
        "layer_mixing",
        "high_coupling",
        "large_file",
        "large_class",
        "large_function",
        "duplication",
        "naming",
        "hardcoded_config",
        "testability",
        "state_management",
        "other",
    ] = Field(description="问题类别")
    location: str = Field(description="问题位置，尽量具体到文件或类/函数")
    evidence: str = Field(description="判断依据")
    impact: str = Field(description="该问题带来的工程影响")
    suggested_direction: str = Field(description="建议的重构方向")


class RefactorHotspot(BaseModel):
    target: str = Field(description="首轮重构热点，例如某个文件、类或模块")
    reason: str = Field(description="为什么适合作为切入点")
    expected_gain: str = Field(description="预期收益")
    risk: Literal["low", "medium", "high"] = Field(description="改动风险等级")


class StructureReport(BaseModel):
    project_summary: str = Field(description="项目整体结构概览")
    module_layers: List[ModuleLayer] = Field(
        default_factory=list,
        description="模块分层总结"
    )
    call_chain: CallChainSummary = Field(description="主入口与核心调用链摘要")
    major_issues: List[StructureIssue] = Field(
        default_factory=list,
        description="主要结构问题"
    )
    hotspots: List[RefactorHotspot] = Field(
        default_factory=list,
        description="首轮重构热点"
    )
    first_refactor_recommendation: str = Field(
        description="建议优先做的首轮重构类型"
    )
    scope_boundary: str = Field(
        description="本轮建议不要触碰的范围或边界"
    )


# =========================
# Refactor planning schema
# =========================

class RefactorStep(BaseModel):
    step_id: int = Field(description="步骤编号")
    title: str = Field(description="步骤名称")
    purpose: str = Field(description="该步骤的目的")
    target_files: List[str] = Field(
        default_factory=list,
        description="涉及文件"
    )
    actions: List[str] = Field(
        default_factory=list,
        description="具体执行动作"
    )
    risk: Literal["low", "medium", "high"] = Field(description="该步骤风险等级")
    compatibility_notes: Optional[str] = Field(
        default=None,
        description="兼容性保护说明"
    )
    done_definition: str = Field(description="如何判断该步骤完成")


class ValidationCheck(BaseModel):
    check_type: Literal[
        "startup",
        "gui_smoke",
        "unit_test",
        "integration_test",
        "file_io",
        "calculation_consistency",
        "manual_review",
        "other",
    ] = Field(description="验证类型")
    description: str = Field(description="验证内容")
    priority: Literal["must", "should", "nice_to_have"] = Field(
        description="优先级"
    )


class RefactorPlan(BaseModel):
    goal: str = Field(description="首轮重构总目标")
    why_this_first: str = Field(description="为什么优先做这个目标")
    in_scope_files: List[str] = Field(
        default_factory=list,
        description="本轮计划范围内文件"
    )
    out_of_scope_files: List[str] = Field(
        default_factory=list,
        description="本轮暂不修改文件"
    )
    steps: List[RefactorStep] = Field(
        default_factory=list,
        description="分步计划"
    )
    expected_benefits: List[str] = Field(
        default_factory=list,
        description="预期收益"
    )
    main_risks: List[str] = Field(
        default_factory=list,
        description="主要风险"
    )
    validation_checks: List[ValidationCheck] = Field(
        default_factory=list,
        description="建议验证项"
    )
    rollback_hint: str = Field(description="回退或缩小改动范围的建议")


# =========================
# Review schema
# =========================

class ReviewFinding(BaseModel):
    title: str = Field(description="审查发现标题")
    severity: Literal["low", "medium", "high"] = Field(description="严重程度")
    impact: str = Field(description="影响说明")
    suggestion: str = Field(description="建议处理方式")


class ReviewReport(BaseModel):
    verdict: Literal["pass", "conditional_pass", "fail"] = Field(
        description="总体结论"
    )
    achieved_goals: List[str] = Field(
        default_factory=list,
        description="已达成的重构目标"
    )
    benefits: List[str] = Field(
        default_factory=list,
        description="本次重构的主要收益"
    )
    findings: List[ReviewFinding] = Field(
        default_factory=list,
        description="发现的问题"
    )
    overall_risk: Literal["low", "medium", "high"] = Field(
        description="整体风险等级"
    )
    next_action: str = Field(description="下一步建议")