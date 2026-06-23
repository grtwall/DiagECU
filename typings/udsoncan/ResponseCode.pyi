from _typeshed import Incomplete

class ResponseCode:
    PositiveResponse: int
    GeneralReject: int
    ServiceNotSupported: int
    SubFunctionNotSupported: int
    IncorrectMessageLengthOrInvalidFormat: int
    ResponseTooLong: int
    BusyRepeatRequest: int
    ConditionsNotCorrect: int
    RequestSequenceError: int
    NoResponseFromSubnetComponent: int
    FailurePreventsExecutionOfRequestedAction: int
    RequestOutOfRange: int
    SecurityAccessDenied: int
    AuthenticationRequired: int
    InvalidKey: int
    ExceedNumberOfAttempts: int
    RequiredTimeDelayNotExpired: int
    SecureDataTransmissionRequired: int
    SecureDataTransmissionNotAllowed: int
    SecureDataVerificationFailed: int
    CertificateVerificationFailed_InvalidTimePeriod: int
    CertificateVerificationFailed_InvalidSignature: int
    CertificateVerificationFailed_InvalidChainOfTrust: int
    CertificateVerificationFailed_InvalidType: int
    CertificateVerificationFailed_InvalidFormat: int
    CertificateVerificationFailed_InvalidContent: int
    CertificateVerificationFailed_InvalidScope: int
    CertificateVerificationFailed_InvalidCertificate: int
    OwnershipVerificationFailed: int
    ChallengeCalculationFailed: int
    SettingAccessRightsFailed: int
    SessionKeyCreationDerivationFailed: int
    ConfigurationDataUsageFailed: int
    DeAuthenticationFailed: int
    UploadDownloadNotAccepted: int
    TransferDataSuspended: int
    GeneralProgrammingFailure: int
    WrongBlockSequenceCounter: int
    RequestCorrectlyReceived_ResponsePending: int
    SubFunctionNotSupportedInActiveSession: int
    ServiceNotSupportedInActiveSession: int
    RpmTooHigh: int
    RpmTooLow: int
    EngineIsRunning: int
    EngineIsNotRunning: int
    EngineRunTimeTooLow: int
    TemperatureTooHigh: int
    TemperatureTooLow: int
    VehicleSpeedTooHigh: int
    VehicleSpeedTooLow: int
    ThrottlePedalTooHigh: int
    ThrottlePedalTooLow: int
    TransmissionRangeNotInNeutral: int
    TransmissionRangeNotInGear: int
    BrakeSwitchNotClosed: int
    ShifterLeverNotInPark: int
    TorqueConverterClutchLocked: int
    VoltageTooHigh: int
    VoltageTooLow: int
    ResourceTemporarilyNotAvailable: int
    GeneralSecurityViolation: Incomplete
    SecuredModeRequested: Incomplete
    InsufficientProtection: Incomplete
    TerminationWithSignatureRequested: Incomplete
    AccessDenied: Incomplete
    VersionNotSupported: Incomplete
    SecuredLinkNotSupported: Incomplete
    CertificateNotAvailable: Incomplete
    AuditTrailInformationNotAvailable: Incomplete
    @classmethod
    def is_supported_by_standard(cls, code: int, standard_version: int) -> bool: ...
    @classmethod
    def get_name(cls, given_id: int) -> str: ...
    @classmethod
    def is_negative(cls, given_id: int) -> bool: ...
