from app.calculation import generate_design_summary
from app.design_requirement_panel import DesignRequirementPanel
from app.file_ops import load_project, save_project


class MainWindow:
    """
    故意让它同时负责：
    - 页面/面板持有
    - 项目加载
    - 项目保存
    - 计算流程触发

    这样 refactor agent 可以识别它的职责偏重。
    """
    def __init__(self):
        self.design_panel = DesignRequirementPanel()
        self.project_data = {}
        self.current_project_path = None

    def load_default_project(self):
        self.current_project_path = "data/default_project.json"
        self.project_data = load_project(self.current_project_path)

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
        return save_project(data, "saved_project.json")

    def run_design_calculation(self):
        validated = self.design_panel.validate()
        return generate_design_summary(validated)

    def run_demo(self):
        print("Project loaded from:", self.current_project_path)
        print()
        print(self.run_design_calculation())
        print()
        saved_path = self.save_current_project()
        print("Project saved to:", saved_path)
