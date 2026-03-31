from app.design_requirement_panel import DesignRequirementPanel
from app.project_service import ProjectService

class MainWindow:
    """
    主窗口只负责界面持有、流程触发，不直接操作底层算法/数据。
    """
    def __init__(self):
        self.design_panel = DesignRequirementPanel()
        self.project_data = {}
        self.current_project_path = None

    def load_default_project(self):
        self.current_project_path = "data/default_project.json"
        self.project_data = ProjectService.load_project(self.current_project_path)

        req = self.project_data.get("requirements", {})
        self.design_panel.set_params(
            req.get("length", ""),
            req.get("width", ""),
            req.get("height", ""),
            req.get("density", "1.0"),
        )

    def save_current_project(self):
        validated = self.design_panel.validate()
        data = {
            "requirements": validated
        }
        # 原 save_project 调用仍保留，方便回滚
        # return save_project(data, "saved_project.json")
        return ProjectService.save_project(data)

    def run_design_calculation(self):
        validated = self.design_panel.validate()
        # 原 generate_design_summary 调用仍保留，方便回滚
        # return generate_design_summary(validated)
        return ProjectService.run_design_calculation(validated)

    def run_demo(self):
        print("Project loaded from:", self.current_project_path)
        print()
        print(self.run_design_calculation())
        print()
        saved_path = self.save_current_project()
        print("Project saved to:", saved_path)
