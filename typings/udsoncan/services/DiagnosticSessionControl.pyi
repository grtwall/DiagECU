from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import latest_standard as latest_standard
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class DiagnosticSessionControl(BaseService):
    supported_negative_response: Incomplete
    class Session(BaseSubfunction):
        __pretty_name__: str
        defaultSession: int
        programmingSession: int
        extendedDiagnosticSession: int
        safetySystemDiagnosticSession: int
    class ResponseData(BaseResponseData):
        session_echo: int
        session_param_records: bytes
        p2_server_max: float | None
        p2_star_server_max: float | None
        def __init__(self, session_echo: int, session_param_records: bytes, p2_server_max: float | None = None, p2_star_server_max: float | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: DiagnosticSessionControl.ResponseData
    @classmethod
    def make_request(cls, session: int) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, standard_version: int = ...) -> DiagnosticSessionControl.InterpretedResponse: ...
