def clamp_limit(limit: int, *, default: int = 10, minimum: int = 1, maximum: int = 100) -> int:
    if limit <= 0:
        return default
    return max(minimum, min(limit, maximum))
