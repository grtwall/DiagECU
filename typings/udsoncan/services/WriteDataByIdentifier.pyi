from udsoncan.exceptions import *
from _typeshed import Incomplete
from typing import Any
from udsoncan import DIDConfig as DIDConfig, DidCodec as DidCodec, check_did_config as check_did_config, fetch_codec_definition_from_config as fetch_codec_definition_from_config, make_did_codec_from_definition as make_did_codec_from_definition
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class WriteDataByIdentifier(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        did_echo: int
        def __init__(self, did_echo: int) -> None: ...
    class InterpretedResponse(Response):
        service_data: WriteDataByIdentifier.ResponseData
    @classmethod
    def make_request(cls, did: int, value: Any, didconfig: DIDConfig) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
