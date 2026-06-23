from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import DataFormatIdentifier as DataFormatIdentifier, MemoryLocation as MemoryLocation
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class RequestDownload(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        max_length: int
        def __init__(self, max_length) -> None: ...
    class InterpretedResponse(Response):
        service_data: RequestDownload.ResponseData
    @classmethod
    def normalize_data_format_identifier(cls, dfi: DataFormatIdentifier | None) -> DataFormatIdentifier: ...
    @classmethod
    def make_request(cls, memory_location: MemoryLocation, dfi: DataFormatIdentifier | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
