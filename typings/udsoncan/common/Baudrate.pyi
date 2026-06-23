from _typeshed import Incomplete

__all__ = ['Baudrate']

class Baudrate:
    baudrate_map: Incomplete
    class Type:
        Fixed: int
        Specific: int
        Identifier: int
        Auto: int
    baudtype: int
    baudrate: int
    def __init__(self, baudrate: int, baudtype: int = ...) -> None: ...
    def make_new_type(self, baudtype: int) -> Baudrate: ...
    def effective_baudrate(self) -> int: ...
    def get_bytes(self) -> bytes: ...
