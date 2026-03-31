from app.utils import validate_positive_number


class DesignRequirementPanel:
    def __init__(self):
        self.params = {
            "length": "",
            "width": "",
            "height": "",
            "density": "1.0",
        }

    def set_params(self, length, width, height, density="1.0"):
        self.params["length"] = length
        self.params["width"] = width
        self.params["height"] = height
        self.params["density"] = density

    def validate(self):
        # 故意写得稍微重复一点
        length = validate_positive_number("length", self.params["length"])
        width = validate_positive_number("width", self.params["width"])
        height = validate_positive_number("height", self.params["height"])

        if self.params["density"] is None:
            raise ValueError("density cannot be None")
        if self.params["density"] == "":
            raise ValueError("density cannot be empty")
        try:
            density = float(self.params["density"])
        except Exception:
            raise ValueError("density must be numeric")
        if density <= 0:
            raise ValueError("density must be > 0")

        return {
            "length": length,
            "width": width,
            "height": height,
            "density": density,
        }
