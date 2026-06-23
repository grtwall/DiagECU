from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import DataFormatIdentifier as DataFormatIdentifier, Filesize as Filesize
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class RequestFileTransfer(BaseService):
    supported_negative_response: Incomplete
    class ModeOfOperation(BaseSubfunction):
        __pretty_name__: str
        AddFile: int
        DeleteFile: int
        ReplaceFile: int
        ReadFile: int
        ReadDir: int
        ResumeFile: int
    @classmethod
    def normalize_data_format_identifier(cls, dfi: DataFormatIdentifier | None) -> DataFormatIdentifier: ...
    class ResponseData(BaseResponseData):
        moop_echo: int
        max_length: int | None
        dfi: DataFormatIdentifier | None
        filesize: Filesize | None
        dirinfo_length: int | None
        fileposition: int | None
        def __init__(self, moop_echo: int, max_length: int | None = None, dfi: DataFormatIdentifier | None = None, filesize: Filesize | None = None, dirinfo_length: int | None = None, fileposition: int | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: RequestFileTransfer.ResponseData
    @classmethod
    def make_request(cls, moop: int, path: str, dfi: DataFormatIdentifier | None = None, filesize: Filesize | int | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, tolerate_zero_padding: bool = True) -> InterpretedResponse: ...
