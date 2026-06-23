from udsoncan.common.DidCodec import DidCodec
from udsoncan.typing import CodecDefinition as CodecDefinition, DIDConfig, IOConfigEntry

__all__ = ['DataIdentifier', 'CodecDefinition', 'check_did_config', 'fetch_codec_definition_from_config', 'make_did_codec_from_definition']

class DataIdentifier:
    BootSoftwareIdentification: int
    ApplicationSoftwareIdentification: int
    ApplicationDataIdentification: int
    BootSoftwareFingerprint: int
    ApplicationSoftwareFingerprint: int
    ApplicationDataFingerprint: int
    ActiveDiagnosticSession: int
    VehicleManufacturerSparePartNumber: int
    VehicleManufacturerECUSoftwareNumber: int
    VehicleManufacturerECUSoftwareVersionNumber: int
    SystemSupplierIdentifier: int
    ECUManufacturingDate: int
    ECUSerialNumber: int
    SupportedFunctionalUnits: int
    VehicleManufacturerKitAssemblyPartNumber: int
    ISOSAEReservedStandardized: int
    VIN: int
    VehicleManufacturerECUHardwareNumber: int
    SystemSupplierECUHardwareNumber: int
    SystemSupplierECUHardwareVersionNumber: int
    SystemSupplierECUSoftwareNumber: int
    SystemSupplierECUSoftwareVersionNumber: int
    ExhaustRegulationOrTypeApprovalNumber: int
    SystemNameOrEngineType: int
    RepairShopCodeOrTesterSerialNumber: int
    ProgrammingDate: int
    CalibrationRepairShopCodeOrCalibrationEquipmentSerialNumber: int
    CalibrationDate: int
    CalibrationEquipmentSoftwareNumber: int
    ECUInstallationDate: int
    ODXFile: int
    Entity: int
    @classmethod
    def name_from_id(cls, did: int) -> str | None: ...

def check_did_config(didlist: int | list[int], didconfig: dict | None) -> DIDConfig: ...
def fetch_codec_definition_from_config(did: int, didconfig: DIDConfig) -> CodecDefinition: ...
def make_did_codec_from_definition(didconfig: CodecDefinition | IOConfigEntry) -> DidCodec: ...
