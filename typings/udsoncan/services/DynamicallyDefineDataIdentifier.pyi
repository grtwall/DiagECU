from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import DynamicDidDefinition as DynamicDidDefinition
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class DynamicallyDefineDataIdentifier(BaseService):
    supported_negative_response: Incomplete
    class Subfunction(BaseSubfunction):
        __pretty_name__: str
        defineByIdentifier: int
        defineByMemoryAddress: int
        clearDynamicallyDefinedDataIdentifier: int
    class ResponseData(BaseResponseData):
        subfunction_echo: int
        did_echo: int | None
        def __init__(self, subfunction_echo: int, did_echo: int | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: DynamicallyDefineDataIdentifier.ResponseData
    @classmethod
    def make_request(cls, subfunction: int, did: int | None = None, diddef: DynamicDidDefinition | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
