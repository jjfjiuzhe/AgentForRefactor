def validate_positive_number(name, value):
    if value is None:
        raise ValueError(f"{name} cannot be None")
    if value == "":
        raise ValueError(f"{name} cannot be empty")
    try:
        value = float(value)
    except Exception:
        raise ValueError(f"{name} must be numeric")
    if value <= 0:
        raise ValueError(f"{name} must be > 0")
    return value
