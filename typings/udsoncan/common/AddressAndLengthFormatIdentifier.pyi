from _typeshed import Incomplete

__all__ = ['AddressAndLengthFormatIdentifier']

class AddressAndLengthFormatIdentifier:
    address_map: Incomplete
    memsize_map: Incomplete
    memorysize_format: int
    address_format: int
    def __init__(self, address_format: int, memorysize_format: int) -> None: ...
    def get_byte_as_int(self) -> int: ...
    def get_byte(self) -> bytes: ...
