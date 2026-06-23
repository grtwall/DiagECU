"""Vehicle communicator for unified CAN and DoIP communication."""

import asyncio
from typing import Optional, Dict, Any
from .can_connection import CANConnection
from .doip_connection import DoIPConnection


class VehicleCommunicator:
    """管理与车辆的通信，支持CAN和DoIP
    
    统一管理CAN和DoIP连接，提供统一的诊断接口。
    """
    
    def __init__(self, config: Dict[str, Any]):
        """初始化车辆通信器
        
        Args:
            config: 包含以下配置：
                - can: CAN连接配置
                - doip: DoIP连接配置
                - default_type: 默认通信类型（can或ethernet）
        """
        self.config = config
        
        self._can: Optional[CANConnection] = None
        self._doip: Optional[DoIPConnection] = None
        
        self._default_type = config.get('default_type', 'can')
        self._is_initialized = False
    
    async def initialize(self) -> bool:
        """初始化通信接口
        
        Returns:
            初始化成功返回True
        """
        try:
            can_config = self.config.get('can', {})
            if can_config:
                self._can = CANConnection(
                    interface=can_config.get('interface', 'can0'),
                    bitrate=can_config.get('bitrate', 500000),
                    request_id=can_config.get('request_id', 0x7E0),
                    response_id=can_config.get('response_id', 0x7E8),
                    config=can_config
                )
                await self._can.open()
            
            doip_config = self.config.get('doip', {})
            if doip_config:
                self._doip = DoIPConnection(
                    ip_address=doip_config.get('ip_address', '192.168.1.100'),
                    port=doip_config.get('port', 13400),
                    protocol_version=doip_config.get('protocol_version', 2),
                    source_address=doip_config.get('source_address', 0x0E00),
                    target_address=doip_config.get('target_address', 0x00E0),
                    config=doip_config
                )
                await self._doip.open()
            
            self._is_initialized = True
            return True
            
        except Exception as e:
            await self.shutdown()
            raise ConnectionError(f"Failed to initialize vehicle communicator: {e}")
    
    async def shutdown(self) -> None:
        """关闭通信接口"""
        if self._can:
            await self._can.close()
            self._can = None
        
        if self._doip:
            await self._doip.close()
            self._doip = None
        
        self._is_initialized = False
    
    def get_can_connection(self) -> Optional[CANConnection]:
        """获取CAN连接实例
        
        Returns:
            CANConnection实例，未初始化时返回None
        """
        return self._can
    
    def get_doip_connection(self) -> Optional[DoIPConnection]:
        """获取DoIP连接实例
        
        Returns:
            DoIPConnection实例，未初始化时返回None
        """
        return self._doip
    
    async def send_diagnostic_request(self,
                                     ecu_id: int,
                                     service: int,
                                     data: bytes = b'',
                                     communication_type: Optional[str] = None,
                                     timeout: float = 2.0) -> bytes:
        """发送诊断请求并等待响应
        
        Args:
            ecu_id: 目标ECU的CAN ID或IP地址
            service: UDS服务ID
            data: 服务数据字节
            communication_type: 通信类型，can或ethernet
            timeout: 超时时间（秒）
        
        Returns:
            响应数据字节
        
        Raises:
            ValueError: 不支持的通信类型
            RuntimeError: 连接未初始化
        """
        comm_type = communication_type or self._default_type
        
        if comm_type == 'can':
            if not self._can:
                raise RuntimeError("CAN connection not initialized")
            
            if service == 0x10:
                session_type = data[0] if data else 0x01
                success = await self._can.change_session(session_type)
                return bytes([0x50, session_type]) if success else bytes([0x7F, 0x10, 0x22])
            
            elif service == 0x22:
                did = (data[0] << 8) | data[1] if len(data) >= 2 else 0
                result = await self._can.read_data_by_identifier(did)
                return bytes([0x62]) + data + result
            
            elif service == 0x2E:
                did = (data[0] << 8) | data[1] if len(data) >= 2 else 0
                write_data = data[2:]
                success = await self._can.write_data_by_identifier(did, write_data)
                return bytes([0x6E]) + data[:2] if success else bytes([0x7F, 0x2E, 0x22])
            
            else:
                raise ValueError(f"Unsupported service: {hex(service)}")
        
        elif comm_type == 'ethernet':
            if not self._doip:
                raise RuntimeError("DoIP connection not initialized")
            
            return await self._doip.send_diagnostic_request(service, data, timeout)
        
        else:
            raise ValueError(f"Unsupported communication type: {comm_type}")
    
    async def change_session(self,
                            session_type: int,
                            communication_type: Optional[str] = None) -> bool:
        """切换诊断会话类型
        
        Args:
            session_type: 会话类型
            communication_type: 通信类型
        
        Returns:
            切换成功返回True
        """
        comm_type = communication_type or self._default_type
        
        if comm_type == 'can' and self._can:
            return await self._can.change_session(session_type)
        elif comm_type == 'ethernet' and self._doip:
            return await self._doip.change_session(session_type)
        
        return False
    
    async def security_access(self,
                             level: int = 1,
                             algorithm: Optional[callable] = None,
                             communication_type: Optional[str] = None) -> bool:
        """执行安全访问
        
        Args:
            level: 安全等级
            algorithm: 安全算法函数
            communication_type: 通信类型
        
        Returns:
            解锁成功返回True
        """
        comm_type = communication_type or self._default_type
        
        if comm_type == 'can' and self._can:
            return await self._can.security_access(level, algorithm)
        elif comm_type == 'ethernet' and self._doip:
            return await self._doip.security_access(level, algorithm)
        
        return False
    
    def get_interface_status(self) -> Dict[str, Any]:
        """获取通信接口状态
        
        Returns:
            包含can_status、doip_status的状态字典
        """
        status = {
            'can_status': None,
            'doip_status': None,
            'is_initialized': self._is_initialized
        }
        
        if self._can:
            status['can_status'] = {
                'is_open': self._can.is_open(),
                'interface': self._can.interface,
                'error_stats': self._can.get_error_stats()
            }
        
        if self._doip:
            status['doip_status'] = {
                'is_open': self._doip.is_open(),
                'ip_address': self._doip.ip_address,
                'error_stats': self._doip.get_error_stats()
            }
        
        return status
    
    def is_initialized(self) -> bool:
        """检查是否已初始化
        
        Returns:
            已初始化返回True
        """
        return self._is_initialized
    
    def __repr__(self) -> str:
        return (f"VehicleCommunicator(is_initialized={self._is_initialized}, "
                f"default_type='{self._default_type}')")
