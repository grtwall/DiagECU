from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import Baudrate as Baudrate
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class LinkControl(BaseService):
    supported_negative_response: Incomplete
    class ControlType(BaseSubfunction):
        __pretty_name__: str
        verifyBaudrateTransitionWithFixedBaudrate: int
        verifyBaudrateTransitionWithSpecificBaudrate: int
        transitionBaudrate: int
    class ResponseData(BaseResponseData):
        control_type_echo: int
        def __init__(self, control_type_echo: int) -> None: ...
    class InterpretedResponse(Response):
        service_data: LinkControl.ResponseData
    @classmethod
    def make_request(cls, control_type: int, baudrate: Baudrate | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
