"""Server client for communication with web server."""

import asyncio
import json
import ssl
from typing import Optional, Dict, Any, Callable
from datetime import datetime


class ServerClient:
    """管理与Web服务器的连接和通信
    
    通过TCP/TLS与服务器通信，使用JSON-RPC协议。
    """
    
    def __init__(self, config: Dict[str, Any]):
        """初始化服务器客户端
        
        Args:
            config: 包含以下配置：
                - url: 服务器URL
                - port: 服务器端口
                - device_id: 设备ID
                - tls_enabled: 是否启用TLS
                - cert_file: 证书文件路径
                - key_file: 私钥文件路径
        """
        self.url = config.get('url', 'localhost')
        self.port = config.get('port', 8080)
        self.device_id = config.get('device_id', 'device_001')
        self.tls_enabled = config.get('tls_enabled', False)
        self.cert_file = config.get('cert_file')
        self.key_file = config.get('key_file')
        
        self._reader: Optional[asyncio.StreamReader] = None
        self._writer: Optional[asyncio.StreamWriter] = None
        self._is_connected = False
        self._request_id = 0
        self._reconnect_delay = 1
        self._max_reconnect_delay = 60
    
    async def connect(self) -> bool:
        """连接服务器，建立TLS加密通道
        
        Returns:
            连接成功返回True，失败返回False
        """
        try:
            if self.tls_enabled:
                ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
                ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
                
                if self.cert_file and self.key_file:
                    ssl_context.load_cert_chain(self.cert_file, self.key_file)
                
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE
                
                self._reader, self._writer = await asyncio.open_connection(
                    self.url,
                    self.port,
                    ssl=ssl_context
                )
            else:
                self._reader, self._writer = await asyncio.open_connection(
                    self.url,
                    self.port
                )
            
            self._is_connected = True
            self._reconnect_delay = 1
            return True
            
        except Exception as e:
            self._is_connected = False
            raise ConnectionError(f"Failed to connect to server: {e}")
    
    async def disconnect(self) -> None:
        """断开与服务器的连接"""
        if self._writer:
            self._writer.close()
            try:
                await self._writer.wait_closed()
            except Exception:
                pass
        
        self._reader = None
        self._writer = None
        self._is_connected = False
    
    async def _send_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """发送JSON-RPC请求
        
        Args:
            method: 方法名
            params: 参数字典
        
        Returns:
            响应字典
        """
        if not self._is_connected or not self._writer:
            raise RuntimeError("Not connected to server")
        
        self._request_id += 1
        
        request = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
            "id": self._request_id
        }
        
        message = json.dumps(request) + '\n'
        self._writer.write(message.encode('utf-8'))
        await self._writer.drain()
        
        response_line = await self._reader.readline()
        if not response_line:
            raise ConnectionError("Connection closed by server")
        
        response = json.loads(response_line.decode('utf-8'))
        return response
    
    async def receive_task(self) -> Optional[Dict[str, Any]]:
        """接收服务器下发的任务指令
        
        Returns:
            任务指令字典，无任务时返回None
        """
        if not self._is_connected or not self._reader:
            return None
        
        try:
            line = await asyncio.wait_for(
                self._reader.readline(),
                timeout=0.1
            )
            
            if not line:
                return None
            
            message = json.loads(line.decode('utf-8'))
            
            if 'method' in message and message['method'] == 'task.submit':
                return message.get('params')
            
            return None
            
        except asyncio.TimeoutError:
            return None
        except Exception:
            return None
    
    async def report_result(self, task_id: str, result: Dict[str, Any]) -> None:
        """上报任务执行结果
        
        Args:
            task_id: 任务ID
            result: 执行结果字典
        """
        params = {
            'task_id': task_id,
            **result
        }
        
        await self._send_request('task.result', params)
    
    async def report_progress(self, task_id: str, progress: Dict[str, Any]) -> None:
        """上报刷写进度
        
        Args:
            task_id: 任务ID
            progress: 进度信息字典
        """
        params = {
            'task_id': task_id,
            **progress
        }
        
        await self._send_request('task.progress', params)
    
    async def report_status(self, status: Dict[str, Any]) -> None:
        """上报设备状态
        
        Args:
            status: 设备状态字典
        """
        params = {
            'device_id': self.device_id,
            **status
        }
        
        await self._send_request('device.status', params)
    
    async def report_alert(self, alert: Dict[str, Any]) -> None:
        """上报告警事件
        
        Args:
            alert: 告警事件字典
        """
        await self._send_request('device.alert', alert)
    
    async def send_heartbeat(self) -> bool:
        """发送心跳
        
        Returns:
            成功返回True
        """
        try:
            params = {
                'device_id': self.device_id,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }
            
            response = await self._send_request('heartbeat', params)
            
            result = response.get('result', {})
            return result.get('status') == 'ok'
            
        except Exception:
            return False
    
    async def reconnect(self) -> bool:
        """重连服务器（指数退避）
        
        Returns:
            重连成功返回True
        """
        await self.disconnect()
        
        await asyncio.sleep(self._reconnect_delay)
        
        self._reconnect_delay = min(
            self._reconnect_delay * 2,
            self._max_reconnect_delay
        )
        
        try:
            return await self.connect()
        except Exception:
            return False
    
    def is_connected(self) -> bool:
        """检查连接状态
        
        Returns:
            已连接返回True，否则返回False
        """
        return self._is_connected
    
    def __repr__(self) -> str:
        return (f"ServerClient(url='{self.url}', port={self.port}, "
                f"device_id='{self.device_id}', is_connected={self._is_connected})")
