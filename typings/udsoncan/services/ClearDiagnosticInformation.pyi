from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import latest_standard as latest_standard
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class ClearDiagnosticInformation(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        def __init__(self) -> None: ...
    class InterpretedResponse(Response):
        service_data: ClearDiagnosticInformation.ResponseData
    @classmethod
    def make_request(cls, group: int = 16777215, memory_selection: int | None = None, standard_version: int = ...) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
