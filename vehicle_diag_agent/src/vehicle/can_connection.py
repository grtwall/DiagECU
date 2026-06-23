from typing import Optional, Dict, Any, List, Callable, cast
import can
import isotp
import udsoncan
import udsoncan.client
import udsoncan.services
from udsoncan.client import Client
from udsoncan.configs import default_client_config
from udsoncan.connections import PythonIsoTpConnection
from can.interfaces.virtual import VirtualBus
from can.interfaces.socketcan import SocketcanBus
from can import BusABC
from udsoncan import ClientConfig


def default_security_algo(seed: bytes, params: dict) -> bytes:
    output_key = bytearray(seed)
    xorkey = bytearray(params.get('xorkey', b'\x12\x34\x56\x78'))
    for i in range(len(seed)):
        output_key[i] = seed[i] ^ xorkey[i % len(xorkey)]
    return bytes(output_key)


class CANConnection:
    def __init__(self,
                 interface: str = 'can0',
                 bitrate: int = 500000,
                 request_id: int = 0x7E0,
                 response_id: int = 0x7E8,
                 bustype: str = 'socketcan',
                 isotp_params: Optional[Dict[str, Any]] = None,
                 uds_config: Optional[ClientConfig] = None,
                 log_config: Optional[str] = None):
        self.interface = interface
        self.bitrate = bitrate
        self.request_id = request_id
        self.response_id = response_id
        self.bustype = bustype
        
        self.isotp_params = isotp_params or self._get_default_isotp_params()
        self.uds_config = uds_config or self._get_default_uds_config()
        self.log_config = log_config
        
        self._bus:Optional[BusABC] = None
        self._stack = None
        self._conn = None
        self._client = None
        self._is_open = False
        self._error_count = 0
        
        if self.log_config:
            udsoncan.setup_logging(self.log_config)
        else:
            udsoncan.setup_logging()
    
    def _get_default_isotp_params(self) -> Dict[str, Any]:
        return {
            'stmin': 32,
            'blocksize': 8,
            'wftmax': 0,
            'tx_data_length': 8,
            'tx_data_min_length': None,
            'tx_padding': 0x00,
            'rx_flowcontrol_timeout': 1000,
            'rx_consecutive_frame_timeout': 1000,
            'max_frame_size': 4095
        }
    
    def _get_default_uds_config(self) -> udsoncan.ClientConfig:
        config = dict(default_client_config)
        
        config['security_algo'] = default_security_algo
        config['security_algo_params'] = dict(xorkey=b'\x12\x34\x56\x78')
        
        config['data_identifiers'] = {
            0xF180: udsoncan.AsciiCodec(10),
            0xF186: udsoncan.DidCodec('B'),
            0xF187: udsoncan.AsciiCodec(20),
            0xF18A: udsoncan.AsciiCodec(10),
            0xF197: udsoncan.AsciiCodec(6),
            0xF193: udsoncan.AsciiCodec(10),
            0xF195: udsoncan.AsciiCodec(10),
            0xF18C: udsoncan.DidCodec('BBBBBBBBBB'),
            0xF190: udsoncan.AsciiCodec(17),
            0xF159: udsoncan.DidCodec('B'),
        }
        
        config['server_address_format'] = 32
        config['server_memorysize_format'] = 32
        config['standard_version'] = 2006
        config['request_timeout'] = 5
        config['dtc_snapshot_did_size'] = 0x01
        
        return cast(udsoncan.ClientConfig,config) 
    
    async def open(self) -> bool:
        try:
            self.open_bus()
            
            self.connect()
            
            self._is_open = True
            return True
            
        except Exception as e:
            self._error_count += 1
            await self.close()
            raise ConnectionError(f"Failed to open CAN connection: {e}")
    
    def open_bus(self) -> None:
        bustype_lower = self.bustype.lower()
        if bustype_lower == "socketcan":
            self._bus = SocketcanBus(channel=self.interface, local_loopback=False)
        elif bustype_lower == "virtual":
            self._bus = VirtualBus(channel=self.interface)
        else:
            self._bus = VirtualBus(channel=self.interface)
    
    def connect(self) -> None:
        if self._conn or self._stack:
            self.disconnect()
        
        address = isotp.Address(
            isotp.AddressingMode.Normal_11bits,
            rxid=self.response_id,
            txid=self.request_id
        )
        if self._bus is None:
            raise RuntimeError("CAN bus is not initialized")

        self._stack = isotp.CanStack(
            bus=self._bus,
            address=address,
            params=self.isotp_params
        )
        self._conn = PythonIsoTpConnection(self._stack)
    
    def disconnect(self) -> None:
        if self._conn and self._conn.is_open():
            self._conn.close()
            self._conn = None
        
        if self._stack:
            self._stack.stop()
            self._stack = None
        
        self._client = None
    
    async def close(self) -> None:
        self.disconnect()
               
        if self._bus:
            self._bus.shutdown()
            self._bus = None
        
        self._is_open = False
    
    def get_client(self) -> Client:
        if not self._conn:
            raise RuntimeError("Connection is not established")
        
        if not self._conn.is_open():
            self._conn.open()
        
        if not self._client:
            self._client = Client(self._conn, config=self.uds_config)
        
        return cast(Client, self._client)
    
    async def change_session(self,session_type: int) -> bool:
        client = self.get_client()
        response = client.change_session(newsession = session_type)
        return response.positive
    
    async def security_access(self, level: int = 1) -> bool:
        client = cast(udsoncan.client.Client, self.get_client())
        response = client.unlock_security_access(level)
        return response.positive
    
    async def read_data_by_identifier(self, dids: List[int]) -> Dict[int, Any]:
        client = self.get_client()
        response = client.read_data_by_identifier(dids)
        
        if response.positive:
            return response.data
        
        raise ValueError("Failed to read DIDs")
    
    async def read_data_by_identifier_first(self, did: int) -> Any:
        client = self.get_client()
        return client.read_data_by_identifier_first(did)
    
    async def write_data_by_identifier(self, did: int, data: bytes) -> bool:
        client = self.get_client()
        response = client.write_data_by_identifier(did, data)
        return response.positive
    
    async def read_dtc_information(self,
                                  sub_function: int = 0x02,
                                  mask: int = 0xFF) -> Dict[str, Any]:
        client = self.get_client()
        response = client.read_dtc_information(sub_function, mask)
        
        if response.positive:
            return {
                'number_of_dtc': response.data.get('number_of_dtc'),
                'dtc_list': response.data.get('dtc_list'),
                'dtcs': response.data.get('dtcs', [])
            }
        
        raise ValueError("Failed to read DTC information")
    
    async def clear_diagnostic_information(self) -> bool:
        client = self.get_client()
        response = client.clear_dtc()
        return response.positive
    
    async def request_download(self,
                              address: int,
                              size: int,
                              data_format: int = 0x00) -> int:
        client = self.get_client()
        
        memloc = udsoncan.MemoryLocation(
            address=address,
            memorysize=size,
            address_format=self.uds_config.get('server_address_format', 16),
            memorysize_format=self.uds_config.get('server_memorysize_format', 8)
        )
        
        response = client.request_download(memloc, data_format)
        
        if response.positive:
            return response.data['max_block_length']
        
        raise ValueError("Failed to request download")
    
    async def transfer_data(self, block_number: int, data: bytes) -> bool:
        client = self.get_client()
        response = client.transfer_data(block_number, data)
        return response.positive
    
    async def request_transfer_exit(self) -> bool:
        client = self.get_client()
        response = client.request_transfer_exit()
        return response.positive
    
    async def routine_control(self,
                             routine_id: int,
                             action: int,
                             data: bytes = b'') -> bytes:
        client = self.get_client()
        response = client.routine_control(routine_id, action, data)
        
        if response.positive:
            return response.data
        
        raise ValueError(f"Routine control failed: {response.code}")
    
    async def tester_present(self, suppress_response: bool = True) -> bool:
        client = self.get_client()
        response = client.tester_present(suppress_response)
        return response.positive
    
    async def ecu_reset(self, reset_type: int) -> bool:
        client = self.get_client()
        response = client.ecu_reset(reset_type)
        return response.positive
    
    async def read_ecu_info(self, dids: Optional[List[int]] = None) -> Dict[str, Any]:
        if dids is None:
            dids = [
                0xF180, 0xF186, 0xF187, 0xF18A, 0xF197,
                0xF193, 0xF195, 0xF18C, 0xF190, 0xF159
            ]
        
        client = self.get_client()
        
        info = {
            'diag_txid': hex(self.request_id),
            'diag_rxid': hex(self.response_id)
        }
        
        client.change_session(
            udsoncan.services.DiagnosticSessionControl.Session.extendedDiagnosticSession
        )
        
        response = client.read_data_by_identifier(dids)
        for did in dids:
            info[hex(did)] = response.data.get(did)
        
        response = client.read_dtc_information(
            udsoncan.services.ReadDTCInformation.DTCInfoType.reportNumberOfDTCByStatusMask,
            status_mask=0xFF
        )
        info['dtc_count'] = response.data.get('number_of_dtc')
        info['dtc_list'] = response.data.get('dtc_list')
        
        return info
    
    def set_security_algorithm(self, algo: Callable, params: Optional[Dict[str, Any]] = None) -> None:
        self.uds_config['security_algo'] = algo
        if params:
            self.uds_config['security_algo_params'] = params
    
    def set_data_identifiers(self, dids: Dict[int, Any]) -> None:
        self.uds_config['data_identifiers'] = dids
    
    def get_error_stats(self) -> Dict[str, Any]:
        stats = {
            'error_count': self._error_count,
            'interface': self.interface,
            'is_open': self._is_open
        }
        
        if self._bus:
            stats['state'] = str(self._bus.state)
        
        return stats
    
    def is_open(self) -> bool:
        return self._is_open
    
    def __repr__(self) -> str:
        return (f"CANConnection(interface='{self.interface}', "
                f"bitrate={self.bitrate}, is_open={self._is_open})")
