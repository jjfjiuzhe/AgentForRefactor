def calculate_area(length, width):
    return length * width


def calculate_volume(length, width, height):
    return length * width * height


def generate_design_summary(params):
    """
    故意把数据提取、计算、文本拼接都混在一起，
    让 refactor agent 有机会识别“职责偏多”。
    """
    length = float(params["length"])
    width = float(params["width"])
    height = float(params["height"])
    density = float(params.get("density", 1.0))

    area = calculate_area(length, width)
    volume = calculate_volume(length, width, height)
    mass = volume * density

    summary = []
    summary.append("=== Design Summary ===")
    summary.append(f"length = {length}")
    summary.append(f"width = {width}")
    summary.append(f"height = {height}")
    summary.append(f"area = {area}")
    summary.append(f"volume = {volume}")
    summary.append(f"density = {density}")
    summary.append(f"mass = {mass}")
    return "\n".join(summary)
