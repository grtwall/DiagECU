from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class ECUReset(BaseService):
    supported_negative_response: Incomplete
    class ResetType(BaseSubfunction):
        __pretty_name__: str
        hardReset: int
        keyOffOnReset: int
        softReset: int
        enableRapidPowerShutDown: int
        disableRapidPowerShutDown: int
    class ResponseData(BaseResponseData):
        reset_type_echo: int
        powerdown_time: int | None
        def __init__(self, reset_type_echo: int, powerdown_time: int | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: ECUReset.ResponseData
    @classmethod
    def make_request(cls, reset_type: int) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
