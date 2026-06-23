from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class ControlDTCSetting(BaseService):
    supported_negative_response: Incomplete
    class SettingType(BaseSubfunction):
        __pretty_name__: str
        on: int
        off: int
        vehicleManufacturerSpecific: Incomplete
        systemSupplierSpecific: Incomplete
    class ResponseData(BaseResponseData):
        setting_type_echo: Incomplete
        def __init__(self, setting_type_echo: int) -> None: ...
    class InterpretedResponse(Response):
        service_data: ControlDTCSetting.ResponseData
    @classmethod
    def make_request(cls, setting_type: int, data: bytes | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
