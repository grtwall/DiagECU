from udsoncan.exceptions import *
from _typeshed import Incomplete
from udsoncan import DIDConfig as DIDConfig, Dtc as Dtc, check_did_config as check_did_config, fetch_codec_definition_from_config as fetch_codec_definition_from_config, latest_standard as latest_standard, make_did_codec_from_definition as make_did_codec_from_definition, valid_standards as valid_standards
from udsoncan.BaseService import BaseResponseData as BaseResponseData, BaseService as BaseService, BaseSubfunction as BaseSubfunction
from udsoncan.Request import Request as Request
from udsoncan.Response import Response as Response
from udsoncan.ResponseCode import ResponseCode as ResponseCode

class ReadDTCInformation(BaseService):
    supported_negative_response: Incomplete
    class ResponseData(BaseResponseData):
        subfunction_echo: int
        dtcs: list[Dtc]
        dtc_count: int | None
        dtc_format: int | None
        status_availability: Dtc.Status | None
        extended_data: list[bytes] | None
        memory_selection_echo: int | None
        functional_group_id: int | None
        severity_availability: Dtc.Severity | None
        def __init__(self, subfunction_echo: int, dtcs: list[Dtc] | None = None, dtc_count: int | None = None, dtc_format: int | None = None, status_availability: Dtc.Status | None = None, extended_data: list[bytes] | None = [], memory_selection_echo: int | None = None, functional_group_id: int | None = None, severity_availability: Dtc.Severity | None = None) -> None: ...
    class InterpretedResponse(Response):
        service_data: ReadDTCInformation.ResponseData
    class Subfunction(BaseSubfunction):
        __pretty_name__: str
        reportNumberOfDTCByStatusMask: int
        reportDTCByStatusMask: int
        reportDTCSnapshotIdentification: int
        reportDTCSnapshotRecordByDTCNumber: int
        reportDTCSnapshotRecordByRecordNumber: int
        reportDTCExtendedDataRecordByDTCNumber: int
        reportNumberOfDTCBySeverityMaskRecord: int
        reportDTCBySeverityMaskRecord: int
        reportSeverityInformationOfDTC: int
        reportSupportedDTCs: int
        reportFirstTestFailedDTC: int
        reportFirstConfirmedDTC: int
        reportMostRecentTestFailedDTC: int
        reportMostRecentConfirmedDTC: int
        reportMirrorMemoryDTCByStatusMask: int
        reportMirrorMemoryDTCExtendedDataRecordByDTCNumber: int
        reportNumberOfMirrorMemoryDTCByStatusMask: int
        reportNumberOfEmissionsRelatedOBDDTCByStatusMask: int
        reportEmissionsRelatedOBDDTCByStatusMask: int
        reportDTCFaultDetectionCounter: int
        reportDTCWithPermanentStatus: int
        reportDTCExtDataRecordByRecordNumber: int
        reportUserDefMemoryDTCByStatusMask: int
        reportUserDefMemoryDTCSnapshotRecordByDTCNumber: int
        reportUserDefMemoryDTCExtDataRecordByDTCNumber: int
        reportWWHOBDDTCByMaskRecord: int
        reportWWHOBDDTCWithPermanentStatus: int
        reportSupportedDTCExtDataRecord: int
        reportDTCInformationByDTCReadinessGroupIdentifier: int
    @classmethod
    def assert_severity_mask(cls, severity_mask: int | None, subfunction: int) -> None: ...
    @classmethod
    def assert_status_mask(cls, status_mask: int | None, subfunction: int) -> None: ...
    @classmethod
    def assert_memory_selection(cls, memory_selection: int | None, subfunction: int) -> None: ...
    @classmethod
    def assert_dtc(cls, dtc: int | None, subfunction: int) -> None: ...
    @classmethod
    def assert_snapshot_record_number(cls, snapshot_record_number: int | None, subfunction: int) -> None: ...
    @classmethod
    def assert_extended_data_record_number(cls, extended_data_record_number: int | None, subfunction: int, maxval: int = 255) -> None: ...
    @classmethod
    def assert_extended_data_size_int_or_dict(cls, extended_data_size: int | dict[int, int] | None, subfunction: int) -> None: ...
    @classmethod
    def assert_functional_group_id(cls, functional_group_id: int | None, subfunction: int) -> None: ...
    @classmethod
    def pack_dtc(cls, dtcid: int) -> bytes: ...
    @classmethod
    def check_subfunction_valid(cls, subfunction: int, standard_version: int = ...) -> None: ...
    @classmethod
    def make_request(cls, subfunction: int, status_mask: int | Dtc.Status | None = None, severity_mask: int | Dtc.Severity | None = None, dtc_class: int | Dtc.DtcClass | None = None, dtc: int | Dtc | None = None, snapshot_record_number: int | None = None, extended_data_record_number: int | None = None, memory_selection: int | None = None, standard_version: int = ..., functional_group_id: int | None = None) -> Request: ...
    @classmethod
    def interpret_response(cls, response: Response, subfunction: int, extended_data_size: int | dict[int, int] | None = None, tolerate_zero_padding: bool = True, ignore_all_zero_dtc: bool = True, dtc_snapshot_did_size: int = 2, didconfig: DIDConfig | None = None, standard_version: int = ...) -> InterpretedResponse: ...
    @classmethod
    def get_extended_data_size(cls, dtc: Dtc, given_size: int | dict[int, int]) -> int: ...
