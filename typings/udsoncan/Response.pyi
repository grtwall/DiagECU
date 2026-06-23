from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class Response:
    Code = ResponseCode
    service: type[BaseService] | None
    subfunction: int | None
    data: bytes | None
    suppress_positive_response: bool
    original_payload: bytes | None
    service_data: BaseResponseData | None
    original_request: Request | None
    positive: bool
    code: Incomplete
    code_name: str
    valid: bool
    invalid_reason: str
    unexpected: bool
    def __init__(self, service: BaseService | type[BaseService] | None = None, code: int | None = None, data: bytes | None = None) -> None: ...
    def get_payload(self) -> bytes: ...
    @classmethod
    def from_payload(cls, payload: bytes) -> Response: ...
    def __len__(self) -> int: ...
