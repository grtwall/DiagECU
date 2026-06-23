from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class AccessTimingParameter(BaseService):
    class AccessType(BaseSubfunction):
        __pretty_name__: str
        readExtendedTimingParameterSet: int
        setTimingParametersToDefaultValues: int
        readCurrentlyActiveTimingParameters: int
        setTimingParametersToGivenValues: int
    class ResponseData(BaseResponseData):
        access_type_echo: int
        timing_param_record: bytes
        def __init__(self, access_type_echo: int, timing_param_record: bytes) -> None: ...
    supported_negative_response: Incomplete
    class InterpretedResponse(Response):
        service_data: AccessTimingParameter.ResponseData
    @classmethod
    def make_request(cls, access_type: int, timing_param_record: bytes | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
