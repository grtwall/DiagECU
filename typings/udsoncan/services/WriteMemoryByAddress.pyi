from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import MemoryLocation as MemoryLocation
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class WriteMemoryByAddress(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        alfid_echo: int
        memory_location_echo: MemoryLocation
        def __init__(self, alfid_echo: int, memory_location_echo: MemoryLocation) -> None: ...
    class InterpretedResponse(Response):
        service_data: WriteMemoryByAddress.ResponseData
    @classmethod
    def make_request(cls, memory_location: MemoryLocation, data: bytes) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, memory_location: MemoryLocation) -> InterpretedResponse: ...
