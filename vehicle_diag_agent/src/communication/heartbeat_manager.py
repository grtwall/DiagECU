"""Heartbeat manager for keeping connection alive."""

import asyncio
from typing import Callable, Optional
from .server_client import ServerClient


class HeartbeatManager:
    """管理与服务器的心跳保活机制
    
    定期发送心跳包，检测连接状态。
    """
    
    def __init__(self,
                 server_client: ServerClient,
                 interval: int = 30,
                 timeout_count: int = 3):
        """初始化心跳管理器
        
        Args:
            server_client: 服务器客户端实例
            interval: 心跳间隔，单位秒，默认30秒
            timeout_count: 超时次数阈值，默认3次
        """
        self.server_client = server_client
        self.interval = interval
        self.timeout_count = timeout_count
        
        self._task: Optional[asyncio.Task] = None
        self._is_running = False
        self._timeout_callback: Optional[Callable] = None
        self._consecutive_failures = 0
    
    async def start(self) -> None:
        """启动心跳发送任务"""
        if self._is_running:
            return
        
        self._is_running = True
        self._task = asyncio.create_task(self._heartbeat_loop())
    
    async def stop(self) -> None:
        """停止心跳发送任务"""
        self._is_running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        self._task = None
    
    def on_heartbeat_timeout(self, callback: Callable) -> None:
        """注册心跳超时回调函数
        
        Args:
            callback: 心跳超时时调用的回调函数
        """
        self._timeout_callback = callback
    
    async def _heartbeat_loop(self) -> None:
        """心跳循环"""
        while self._is_running:
            try:
                success = await self.server_client.send_heartbeat()
                
                if success:
                    self._consecutive_failures = 0
                else:
                    self._consecutive_failures += 1
                    
                    if self._consecutive_failures >= self.timeout_count:
                        if self._timeout_callback:
                            await self._timeout_callback()
                        
                        self._consecutive_failures = 0
                
                await asyncio.sleep(self.interval)
                
            except asyncio.CancelledError:
                break
            except Exception:
                self._consecutive_failures += 1
                
                if self._consecutive_failures >= self.timeout_count:
                    if self._timeout_callback:
                        await self._timeout_callback()
                    
                    self._consecutive_failures = 0
                
                await asyncio.sleep(self.interval)
    
    def get_status(self) -> dict:
        """获取心跳状态
        
        Returns:
            包含is_running、consecutive_failures等的状态字典
        """
        return {
            'is_running': self._is_running,
            'interval': self.interval,
            'consecutive_failures': self._consecutive_failures,
            'timeout_count': self.timeout_count
        }
    
    def __repr__(self) -> str:
        return (f"HeartbeatManager(interval={self.interval}, "
                f"is_running={self._is_running}, "
                f"consecutive_failures={self._consecutive_failures})")
