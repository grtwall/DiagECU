"""DoIP connection using doipclient.

Reference: https://pypi.org/project/doipclient/
"""

import asyncio
from typing import Optional, Dict, Any
from doipclient import DoIPClient
from doipclient.connectors import DoIPClientUDSConnector
import udsoncan
from udsoncan.client import Client as UDSClient


class DoIPConnection:
    """DoIP连接，封装doipclient
    
    提供车载以太网上的UDS诊断服务，支持ISO 13400标准。
    可以作为udsoncan的传输层使用。
    
    参考：https://pypi.org/project/doipclient/
    """
    
    def __init__(self,
                 ip_address: str,
                 port: int = 13400,
                 protocol_version: int = 2,
                 source_address: int = 0x0E00,
                 target_address: int = 0x00E0,
                 auto_reconnect: bool = False,
                 close_connection: bool = False,
                 config: Optional[Dict[str, Any]] = None):
        """初始化DoIP连接
        
        Args:
            ip_address: ECU的IP地址
            port: DoIP端口，默认13400（ISO 13400标准端口）
            protocol_version: DoIP协议版本，默认2
            source_address: 客户端逻辑地址
            target_address: 目标ECU逻辑地址
            auto_reconnect: 是否自动重连TCP连接
            close_connection: 是否在关闭时关闭连接
            config: 额外配置
        """
        self.ip_address = ip_address
        self.port = port
        self.protocol_version = protocol_version
        self.source_address = source_address
        self.target_address = target_address
        self.auto_reconnect = auto_reconnect
        self.close_connection = close_connection
        self.config = config or {}
        
        self._doip_client: Optional[DoIPClient] = None
        self._uds_connector: Optional[DoIPClientUDSConnector] = None
        self._uds_client: Optional[udsoncan.Client] = None
        self._is_open = False
        self._error_count = 0
    
    async def open(self) -> bool:
        """打开DoIP连接
        
        Returns:
            打开成功返回True，失败返回False
        """
        try:
            self._doip_client = DoIPClient(
                ecu_ip_address=self.ip_address,
                ecu_logical_address=self.target_address,
                port=self.port,
                protocol_version=self.protocol_version,
                client_logical_address=self.source_address,
                auto_reconnect_tcp=self.auto_reconnect
            )
            
            self._uds_connector = DoIPClientUDSConnector(
                self._doip_client,
                close_connection=self.close_connection
            )
            
            uds_config = self.config.get('uds_config', udsoncan.configs.default_client_config.copy())
            request_timeout = self.config.get('request_timeout', 2.0)
            
            self._uds_client = udsoncan.Client(
                self._uds_connector,
                request_timeout=request_timeout,
                config=uds_config
            )
            
            self._is_open = True
            return True
            
        except Exception as e:
            self._error_count += 1
            await self.close()
            raise ConnectionError(f"Failed to open DoIP connection: {e}")
    
    async def close(self) -> None:
        """关闭DoIP连接"""
        if self._uds_client:
            try:
                self._uds_client.close()
            except Exception:
                pass
            self._uds_client = None
        
        self._uds_connector = None
        
        if self._doip_client:
            try:
                self._doip_client.close()
            except Exception:
                pass
            self._doip_client = None
        
        self._is_open = False
    
    def get_doip_client(self) -> DoIPClient:
        """获取doipclient实例
        
        Returns:
            DoIPClient实例
        
        Raises:
            RuntimeError: 连接未打开
        """
        if not self._is_open or not self._doip_client:
            raise RuntimeError("DoIP connection is not open")
        return self._doip_client
    
    def get_uds_client(self) -> UDSClient:
        """获取udsoncan客户端实例
        
        Returns:
            udsoncan.Client实例
        
        Raises:
            RuntimeError: 连接未打开
        """
        if not self._is_open or not self._uds_client:
            raise RuntimeError("DoIP connection is not open")
        return self._uds_client
    
    async def reconnect(self) -> bool:
        """重连DoIP连接
        
        Returns:
            重连成功返回True
        """
        if self._doip_client:
            try:
                self._doip_client.reconnect()
                return True
            except Exception:
                return False
        return False
    
    async def change_session(self, session_type: int) -> bool:
        """切换诊断会话类型
        
        Args:
            session_type: 会话类型
                - 0x01: 默认会话
                - 0x02: 编程会话
                - 0x03: 扩展诊断会话
        
        Returns:
            切换成功返回True
        """
        client = self.get_uds_client()
        response = client.change_session(session_type)
        return response.positive
    
    async def security_access(self,
                             level: int = 1,
                             algorithm: Optional[callable] = None,
                             algorithm_params: Optional[Dict[str, Any]] = None) -> bool:
        """执行安全访问
        
        Args:
            level: 安全等级
            algorithm: 安全算法函数
            algorithm_params: 安全算法参数
        
        Returns:
            解锁成功返回True
        """
        client = self.get_uds_client()
        
        if algorithm:
            client.set_config('security_algo', algorithm)
            if algorithm_params:
                client.set_config('security_algo_params', algorithm_params)
        
        response = client.security_access(level)
        return response.positive
    
    async def read_data_by_identifier(self, did: int) -> bytes:
        """读取数据ByID（SID 0x22）
        
        Args:
            did: 数据标识符
        
        Returns:
            读取的数据字节
        """
        client = self.get_uds_client()
        response = client.read_data_by_identifier([did])
        
        if response.positive and did in response.service_data:
            return response.service_data[did]
        
        raise ValueError(f"Failed to read DID {hex(did)}")
    
    async def read_data_by_identifier_first(self, did: int) -> Any:
        """读取单个DID的值（简化方法）
        
        Args:
            did: 数据标识符
        
        Returns:
            解码后的DID值
        """
        client = self.get_uds_client()
        return client.read_data_by_identifier_first(did)
    
    async def write_data_by_identifier(self, did: int, data: bytes) -> bool:
        """写入数据ByID（SID 0x2E）
        
        Args:
            did: 数据标识符
            data: 待写入数据
        
        Returns:
            写入成功返回True
        """
        client = self.get_uds_client()
        response = client.write_data_by_identifier(did, data)
        return response.positive
    
    async def read_dtc_information(self,
                                  sub_function: int = 0x02,
                                  mask: int = 0xFF) -> list:
        """读取DTC信息（SID 0x19）
        
        Args:
            sub_function: 子功能
            mask: 状态掩码
        
        Returns:
            DTC列表
        """
        client = self.get_uds_client()
        response = client.read_dtc_information(sub_function, mask)
        
        if response.positive:
            dtcs = []
            if 'dtcs' in response.service_data:
                for dtc in response.service_data['dtcs']:
                    dtcs.append({
                        'dtc_code': dtc.id,
                        'status': dtc.status,
                        'severity': getattr(dtc, 'severity', None)
                    })
            return dtcs
        
        raise ValueError("Failed to read DTC information")
    
    async def clear_diagnostic_information(self) -> bool:
        """清除诊断信息（SID 0x14）
        
        Returns:
            清除成功返回True
        """
        client = self.get_uds_client()
        response = client.clear_diagnostic_information()
        return response.positive
    
    async def request_download(self,
                              address: int,
                              size: int,
                              data_format: int = 0x00) -> int:
        """请求下载（SID 0x34）
        
        Args:
            address: 内存起始地址
            size: 数据大小（字节）
            data_format: 数据格式标识符
        
        Returns:
            最大块长度
        """
        client = self.get_uds_client()
        
        memloc = udsoncan.MemoryLocation(
            address=address,
            memorysize=size,
            address_format=client.config.get('server_address_format', 16),
            memorysize_format=client.config.get('server_memorysize_format', 8)
        )
        
        response = client.request_download(memloc, data_format)
        
        if response.positive:
            return response.service_data['max_block_length']
        
        raise ValueError("Failed to request download")
    
    async def transfer_data(self, block_number: int, data: bytes) -> bool:
        """传输数据（SID 0x36）
        
        Args:
            block_number: 块序号
            data: 数据字节
        
        Returns:
            传输成功返回True
        """
        client = self.get_uds_client()
        response = client.transfer_data(block_number, data)
        return response.positive
    
    async def request_transfer_exit(self) -> bool:
        """请求传输退出（SID 0x37）
        
        Returns:
            退出成功返回True
        """
        client = self.get_uds_client()
        response = client.request_transfer_exit()
        return response.positive
    
    async def routine_control(self,
                             routine_id: int,
                             action: int,
                             data: bytes = b'') -> bytes:
        """例程控制（SID 0x31）
        
        Args:
            routine_id: 例程ID
            action: 动作类型
            data: 例程数据
        
        Returns:
            例程响应数据
        """
        client = self.get_uds_client()
        response = client.routine_control(routine_id, action, data)
        
        if response.positive:
            return response.service_data
        
        raise ValueError(f"Routine control failed: {response.code}")
    
    async def tester_present(self, suppress_response: bool = True) -> bool:
        """发送测试器在线信号（SID 0x3E）
        
        Args:
            suppress_response: 是否抑制响应
        
        Returns:
            成功返回True
        """
        client = self.get_uds_client()
        response = client.tester_present(suppress_response)
        return response.positive
    
    async def ecu_reset(self, reset_type: int) -> bool:
        """ECU复位（SID 0x11）
        
        Args:
            reset_type: 复位类型
        
        Returns:
            复位成功返回True
        """
        client = self.get_uds_client()
        response = client.ecu_reset(reset_type)
        return response.positive
    
    async def vehicle_identification(self) -> Optional[Dict[str, Any]]:
        """车辆识别请求
        
        Returns:
            车辆信息字典
        """
        doip_client = self.get_doip_client()
        
        try:
            response = doip_client.vehicle_identification_request()
            
            if response:
                return {
                    'vin': response.get('vin'),
                    'logical_address': response.get('logical_address'),
                    'eid': response.get('eid'),
                    'gid': response.get('gid')
                }
        except Exception:
            pass
        
        return None
    
    def get_error_stats(self) -> Dict[str, Any]:
        """获取DoIP错误统计
        
        Returns:
            包含error_count等统计信息
        """
        return {
            'error_count': self._error_count,
            'ip_address': self.ip_address,
            'port': self.port,
            'is_open': self._is_open
        }
    
    def is_open(self) -> bool:
        """检查连接是否已打开
        
        Returns:
            已打开返回True
        """
        return self._is_open
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        asyncio.run(self.close())
    
    def __repr__(self) -> str:
        return (f"DoIPConnection(ip_address='{self.ip_address}', "
                f"port={self.port}, is_open={self._is_open})")
