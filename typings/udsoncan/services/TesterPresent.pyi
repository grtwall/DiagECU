from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class TesterPresent(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        subfunction_echo: int
        def __init__(self, subfunction_echo: int) -> None: ...
    class InterpretedResponse(Response):
        service_data: TesterPresent.ResponseData
    @classmethod
    def make_request(cls) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
