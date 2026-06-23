from udsoncan.exceptions import *
from _typeshed import Incomplete
from typing import Any
from udsoncan import CodecDefinition as CodecDefinition, DidCodec as DidCodec, IOConfig as IOConfig, IOConfigEntry as IOConfigEntry, IOMasks as IOMasks, IOValues as IOValues
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode
from udsoncan.common.dids import fetch_codec_definition_from_config as fetch_codec_definition_from_config, make_did_codec_from_definition as make_did_codec_from_definition

class InputOutputControlByIdentifier(BaseService):
    class ControlParam(BaseSubfunction):
        __pretty_name__: str
        returnControlToECU: int
        resetToDefault: int
        freezeCurrentState: int
        shortTermAdjustment: int
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        did_echo: int
        control_param_echo: int | None
        decoded_data: Any | None
        def __init__(self, did_echo: int, control_param_echo: int | None = None, decoded_data: Any | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: InputOutputControlByIdentifier.ResponseData
    @classmethod
    def make_request(cls, did: int, control_param: int | None = None, values: list[Any] | dict[str, Any] | IOValues | None = None, masks: list[str] | dict[str, bool] | IOMasks | bool | None = None, ioconfig: IOConfig | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, control_param: int | None = None, tolerate_zero_padding: bool = True, ioconfig: IOConfig | None = None) -> InterpretedResponse: ...
