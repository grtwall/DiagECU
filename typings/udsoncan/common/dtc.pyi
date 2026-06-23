from typing import Any

__all__ = ['Dtc']

class Dtc:
    class Format:
        ISO15031_6: int
        SAE_J2012_DA_DTCFormat_00: int
        ISO14229_1: int
        SAE_J1939_73: int
        ISO11992_4: int
        SAE_J2012_DA_DTCFormat_04: int
        @classmethod
        def get_name(cls, given_id: int | None) -> str | None: ...
    class FunctionalGroupIdentifiers:
        EMISSIONS_SYSTEM_GROUP: int
        SAFETY_SYSTEM_GROUP: int
        VOBD_SYSTEM: int
    class Status:
        test_failed: bool
        test_failed_this_operation_cycle: bool
        pending: bool
        confirmed: bool
        test_not_completed_since_last_clear: bool
        test_failed_since_last_clear: bool
        test_not_completed_this_operation_cycle: bool
        warning_indicator_requested: bool
        def __init__(self, test_failed: bool = False, test_failed_this_operation_cycle: bool = False, pending: bool = False, confirmed: bool = False, test_not_completed_since_last_clear: bool = False, test_failed_since_last_clear: bool = False, test_not_completed_this_operation_cycle: bool = False, warning_indicator_requested: bool = False) -> None: ...
        def get_byte_as_int(self) -> int: ...
        def get_byte(self) -> bytes: ...
        def set_byte(self, byte: bytes | int) -> None: ...
        @classmethod
        def from_byte(cls, byte: bytes | int) -> Dtc.Status: ...
    class Severity:
        maintenance_only: bool
        check_at_next_exit: bool
        check_immediately: bool
        def __init__(self, maintenance_only: bool = False, check_at_next_exit: bool = False, check_immediately: bool = False) -> None: ...
        def get_byte_as_int(self) -> int: ...
        def get_byte(self) -> bytes: ...
        def set_byte(self, byte: bytes | int) -> None: ...
        @classmethod
        def from_byte(cls, byte: bytes | int) -> Dtc.Severity: ...
        @property
        def available(self): ...
    class Snapshot:
        record_number: int | None
        did: int | None
        data: bytes | None
        raw_data: bytes | None
    class ExtendedData:
        record_number: int | None
        raw_data: bytes | None
    class DtcClass:
        class0: bool
        class1: bool
        class2: bool
        class3: bool
        class4: bool
        def __init__(self, class0: bool = False, class1: bool = False, class2: bool = False, class3: bool = False, class4: bool = False) -> None: ...
        def get_byte_as_int(self) -> int: ...
        def get_byte(self) -> bytes: ...
        def set_byte(self, byte: bytes | int) -> None: ...
        @property
        def available(self): ...
        @classmethod
        def from_byte(cls, byte: bytes | int) -> Dtc.DtcClass: ...
    id: int
    status: Dtc.Status
    snapshots: list[Dtc.Snapshot | int]
    extended_data: list['Dtc.ExtendedData']
    severity: Dtc.Severity
    dtc_class: Dtc.DtcClass
    functional_unit: Any
    fault_counter: int | None
    def __init__(self, dtcid: int) -> None: ...
    def id_iso(self) -> str: ...
