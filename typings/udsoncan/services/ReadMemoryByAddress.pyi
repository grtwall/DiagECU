from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import MemoryLocation as MemoryLocation
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class ReadMemoryByAddress(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        memory_block: bytes
        def __init__(self, memory_block: bytes) -> None: ...
    class InterpretedResponse(Response):
        service_data: ReadMemoryByAddress.ResponseData
    @classmethod
    def make_request(cls, memory_location: MemoryLocation) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
