from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class RoutineControl(BaseService):
    class ControlType(BaseSubfunction):
        __pretty_name__: str
        startRoutine: int
        stopRoutine: int
        requestRoutineResults: int
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        control_type_echo: int
        routine_id_echo: int
        routine_status_record: bytes
        def __init__(self, control_type_echo: int, routine_id_echo: int, routine_status_record: bytes) -> None: ...
    class InterpretedResponse(Response):
        service_data: RoutineControl.ResponseData
    @classmethod
    def make_request(cls, routine_id: int, control_type: int, data: bytes | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
