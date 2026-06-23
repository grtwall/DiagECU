from typing import Any, Callable, TypedDict
from udsoncan.common.DidCodec import DidCodec as DidCodec

SecurityAlgoType = Callable[[int, bytes, Any], bytes]
Nrc78CallbackType = Callable[[], None]
CodecDefinition = str | DidCodec | type[DidCodec]
DIDConfig = dict[int | str, CodecDefinition]

class IOConfigEntry(TypedDict, total=False):
    codec: CodecDefinition
    mask: dict[str, int]
    mask_size: int
IOConfig = dict[int | str, IOConfigEntry | CodecDefinition]

class ClientConfig(TypedDict, total=False):
    exception_on_negative_response: bool
    exception_on_invalid_response: bool
    exception_on_unexpected_response: bool
    security_algo: SecurityAlgoType | None
    security_algo_params: Any | None
    tolerate_zero_padding: bool
    ignore_all_zero_dtc: bool
    dtc_snapshot_did_size: int
    server_address_format: int | None
    server_memorysize_format: int | None
    data_identifiers: DIDConfig
    input_output: IOConfig
    request_timeout: float
    p2_timeout: float
    p2_star_timeout: float
    standard_version: int
    use_server_timing: bool
    logger_name: str
    extended_data_size: int | dict[int, int] | None
    nrc78_callback: Nrc78CallbackType | None
