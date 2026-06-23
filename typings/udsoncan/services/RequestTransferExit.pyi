from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class RequestTransferExit(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        parameter_records: bytes
        def __init__(self, parameter_records: bytes) -> None: ...
    class InterpretedResponse(Response):
        service_data: RequestTransferExit.ResponseData
    @classmethod
    def make_request(cls, data: bytes | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
