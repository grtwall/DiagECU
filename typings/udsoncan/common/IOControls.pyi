from typing import Any

__all__ = ['IOMasks', 'IOValues']

class IOMasks:
    maskdict: dict[str, bool]
    def __init__(self, *args: str, **kwargs: bool) -> None: ...
    def get_dict(self): ...

class IOValues:
    args: tuple
    kwargs: dict[str, Any]
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
