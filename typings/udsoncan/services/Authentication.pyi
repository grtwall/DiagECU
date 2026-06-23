from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class AuthenticationReturnParameter:
    RequestAccepted: int
    GeneralReject: int
    AuthenticationConfiguration_APCE: int
    AuthenticationConfiguration_ACR_with_asymmetric_cryptography: int
    AuthenticationConfiguration_ACR_with_symmetric_cryptography: int
    DeAuthentication_successful: int
    CertificateVerified_OwnershipVerificationNecessary: int
    OwnershipVerified_AuthenticationComplete: int
    CertificateVerified: int

class Authentication(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        authentication_task_echo: int
        return_value: int
        challenge_server: bytes | None
        ephemeral_public_key_server: bytes | None
        certificate_server: bytes | None
        proof_of_ownership_server: bytes | None
        session_key_info: bytes | None
        algorithm_indicator: bytes | None
        needed_additional_parameter: bytes | None
        def __init__(self, authentication_task_echo: int, return_value: int, challenge_server: bytes | None = None, ephemeral_public_key_server: bytes | None = None, certificate_server: bytes | None = None, proof_of_ownership_server: bytes | None = None, session_key_info: bytes | None = None, algorithm_indicator: bytes | None = None, needed_additional_parameter: bytes | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: Authentication.ResponseData
    class AuthenticationTask(BaseSubfunction):
        __pretty_name__: str
        deAuthenticate: int
        verifyCertificateUnidirectional: int
        verifyCertificateBidirectional: int
        proofOfOwnership: int
        transmitCertificate: int
        requestChallengeForAuthentication: int
        verifyProofOfOwnershipUnidirectional: int
        verifyProofOfOwnershipBidirectional: int
        authenticationConfiguration: int
    @classmethod
    def make_request(cls, authentication_task: int, communication_configuration: int | None = None, certificate_client: bytes | None = None, challenge_client: bytes | None = None, algorithm_indicator: bytes | None = None, certificate_evaluation_id: int | None = None, certificate_data: bytes | None = None, proof_of_ownership_client: bytes | None = None, ephemeral_public_key_client: bytes | None = None, additional_parameter: bytes | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response) -> InterpretedResponse: ...
