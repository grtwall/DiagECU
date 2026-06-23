from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class SecurityAccess(BaseService):
    supported_negative_response: Incomplete
    class Mode:
        RequestSeed: int
        SendKey: int
    class ResponseData(BaseResponseData):
        security_level_echo: int
        seed: bytes | None
        def __init__(self, security_level_echo: int, seed: bytes | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: SecurityAccess.ResponseData
    @classmethod
    def normalize_level(cls, mode: int, level: int) -> int: ...
    @classmethod
    def make_request(cls, level: int, mode: int, data=...) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, mode: int) -> InterpretedResponse: ...
    @classmethod
    def validate_mode(cls, mode: int): ...
