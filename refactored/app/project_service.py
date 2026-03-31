from app.calculation import generate_design_summary
from app.file_ops import load_project, save_project

class ProjectService:
    """
    提供设计项目的核心业务流程和数据读写操作。
    与主窗口等 UI 层解耦。
    """
    @staticmethod
    def load_project(path):
        """
        读取项目数据。
        """
        return load_project(path)

    @staticmethod
    def save_project(data, filename="saved_project.json"):
        """
        保存项目数据。
        """
        return save_project(data, filename)

    @staticmethod
    def run_design_calculation(requirements_dict):
        """
        对给定的设计参数执行计算并生成摘要。
        """
        return generate_design_summary(requirements_dict)
