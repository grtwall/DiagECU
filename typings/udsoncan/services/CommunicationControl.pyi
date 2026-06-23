from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import CommunicationType as CommunicationType, latest_standard as latest_standard
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class CommunicationControl(BaseService):
    class ControlType(BaseSubfunction):
        __pretty_name__: str
        enableRxAndTx: int
        enableRxAndDisableTx: int
        disableRxAndEnableTx: int
        disableRxAndTx: int
        enableRxAndDisableTxWithEnhancedAddressInformation: int
        enableRxAndTxWithEnhancedAddressInformation: int
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        control_type_echo: int
        def __init__(self, control_type_echo: int) -> None: ...
    class InterpretedResponse(Response):
        service_data: CommunicationControl.ResponseData
    @classmethod
    def normalize_communication_type(self, communication_type: int | bytes | CommunicationType) -> CommunicationType: ...
    @classmethod
    def make_request(cls, control_type: int, communication_type: CommunicationType, node_id: int | None = None, standard_version=...) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
