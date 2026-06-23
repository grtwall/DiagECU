from udsoncan.exceptions import *
from _typeshed import Incomplete
from typing import Any
from udsoncan import DIDConfig as DIDConfig, DidCodec as DidCodec, check_did_config as check_did_config, fetch_codec_definition_from_config as fetch_codec_definition_from_config, make_did_codec_from_definition as make_did_codec_from_definition
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class ReadDataByIdentifier(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        values: dict[int, Any]
        def __init__(self, values: dict[int, Any]) -> None: ...
    class InterpretedResponse(Response):
        service_data: ReadDataByIdentifier.ResponseData
    @classmethod
    def validate_didlist_input(cls, dids: int | list[int]) -> list[int]: ...
    @classmethod
    def make_request(cls, didlist: int | list[int], didconfig: DIDConfig | None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, didlist: int | list[int], didconfig: DIDConfig, tolerate_zero_padding: bool = True) -> InterpretedResponse: ...
