from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class SecuredDataTransmission(BaseService):
    class Code:
        GeneralSecurityViolation: Incomplete
        SecuredModeRequested: Incomplete
        InsufficientProtection: Incomplete
        TerminationWithSignatureRequested: Incomplete
        AccessDenied: Incomplete
        VersionNotSupported: Incomplete
        SecuredLinkNotSupported: Incomplete
        CertificateNotAvailable: Incomplete
        AuditTrailInformationNotAvailable: Incomplete
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        def __init__(self) -> None: ...
    class InterpretedResponse(Response):
        service_data: SecuredDataTransmission.ResponseData
    @classmethod
    def make_request(cls) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
