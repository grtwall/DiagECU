"""State manager for device state monitoring and reporting."""

import asyncio
from typing import Optional, Dict, Any, List
from datetime import datetime
import time
from ..communication.server_client import ServerClient
from ..vehicle.vehicle_communicator import VehicleCommunicator
from .hardware_monitor import HardwareMonitor
from .alert_manager import AlertManager
from ..models.state_models import (
    OnlineStatus, InterfaceStatus, HardwareStatus,
    CommunicationStats, DeviceStatus
)


class StateManager:
    """设备状态管理和监控
    
    定期监控设备状态、硬件状态，并上报给服务器。
    """
    
    def __init__(self,
                 server_client: ServerClient,
                 vehicle_comm: Optional[VehicleCommunicator] = None,
                 alert_manager: Optional[AlertManager] = None,
                 report_interval: int = 60,
                 hardware_monitor_interval: int = 10,
                 config: Optional[Dict[str, Any]] = None):
        """初始化状态管理器
        
        Args:
            server_client: 服务器客户端实例
            vehicle_comm: 车辆通信器实例
            alert_manager: 告警管理器实例
            report_interval: 状态上报间隔（秒）
            hardware_monitor_interval: 硬件监控间隔（秒）
            config: 配置字典
        """
        self.server_client = server_client
        self.vehicle_comm = vehicle_comm
        self.alert_manager = alert_manager
        self.report_interval = report_interval
        self.hardware_monitor_interval = hardware_monitor_interval
        self.config = config or {}
        
        self._task: Optional[asyncio.Task] = None
        self._is_running = False
        self._start_time = time.time()
        
        self._current_tasks: List[str] = []
        self._task_status: Dict[str, str] = {}
        
        self._communication_stats = CommunicationStats()
        
        self._cpu_threshold = self.config.get('cpu_threshold', 90)
        self._memory_threshold = self.config.get('memory_threshold', 90)
        self._disk_threshold = self.config.get('disk_threshold', 90)
    
    async def start(self) -> None:
        """启动状态监控和上报任务"""
        if self._is_running:
            return
        
        self._is_running = True
        self._start_time = time.time()
        self._task = asyncio.create_task(self._monitor_loop())
    
    async def stop(self) -> None:
        """停止状态监控"""
        self._is_running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        self._task = None
    
    async def _monitor_loop(self) -> None:
        """监控循环"""
        while self._is_running:
            try:
                await self._check_hardware_status()
                
                await self._report_device_status()
                
                await asyncio.sleep(self.report_interval)
                
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(self.report_interval)
    
    async def _check_hardware_status(self) -> None:
        """检查硬件状态并触发告警"""
        cpu_usage = HardwareMonitor.get_cpu_usage()
        if cpu_usage > self._cpu_threshold:
            if self.alert_manager:
                await self.alert_manager.report_resource_warning(
                    source='hardware_monitor',
                    message=f'CPU使用率过高: {cpu_usage:.1f}%',
                    details={'cpu_usage': cpu_usage}
                )
        
        memory = HardwareMonitor.get_memory_usage()
        if memory['percent'] > self._memory_threshold:
            if self.alert_manager:
                await self.alert_manager.report_resource_warning(
                    source='hardware_monitor',
                    message=f'内存使用率过高: {memory["percent"]:.1f}%',
                    details={'memory_usage': memory['percent']}
                )
        
        disk = HardwareMonitor.get_disk_usage()
        if disk['percent'] > self._disk_threshold:
            if self.alert_manager:
                await self.alert_manager.report_resource_warning(
                    source='hardware_monitor',
                    message=f'磁盘使用率过高: {disk["percent"]:.1f}%',
                    details={'disk_usage': disk['percent']}
                )
    
    async def _report_device_status(self) -> None:
        """上报设备状态"""
        try:
            status = self.get_device_status()
            await self.server_client.report_status(status.dict())
        except Exception:
            pass
    
    def get_device_status(self) -> DeviceStatus:
        """获取设备完整状态
        
        Returns:
            设备状态模型
        """
        hardware_status = self.get_hardware_status()
        
        uptime = int(time.time() - self._start_time)
        
        online_status = OnlineStatus.ONLINE
        if self._current_tasks:
            online_status = OnlineStatus.BUSY
        
        return DeviceStatus(
            device_id=self.server_client.device_id,
            online_status=online_status,
            current_tasks=self._current_tasks,
            hardware_status=hardware_status,
            communication_stats=self._communication_stats,
            uptime=uptime
        )
    
    def get_hardware_status(self) -> HardwareStatus:
        """获取硬件状态
        
        Returns:
            硬件状态模型
        """
        cpu_usage = HardwareMonitor.get_cpu_usage()
        memory = HardwareMonitor.get_memory_usage()
        disk = HardwareMonitor.get_disk_usage()
        
        can_status = InterfaceStatus.OK
        doip_status = InterfaceStatus.OK
        
        if self.vehicle_comm:
            interface_status = self.vehicle_comm.get_interface_status()
            
            if interface_status.get('can_status'):
                can_info = interface_status['can_status']
                if not can_info.get('is_open', False):
                    can_status = InterfaceStatus.UNAVAILABLE
                elif can_info.get('error_stats', {}).get('error_count', 0) > 0:
                    can_status = InterfaceStatus.ERROR
            
            if interface_status.get('doip_status'):
                doip_info = interface_status['doip_status']
                if not doip_info.get('is_open', False):
                    doip_status = InterfaceStatus.UNAVAILABLE
        
        return HardwareStatus(
            can_interface=can_status,
            ethernet_interface=doip_status,
            cpu_usage=cpu_usage,
            memory_usage=memory['percent'],
            disk_usage=disk['percent']
        )
    
    def update_task_status(self, task_id: str, status: str) -> None:
        """更新任务状态
        
        Args:
            task_id: 任务ID
            status: 任务状态
        """
        self._task_status[task_id] = status
        
        if status == 'running' and task_id not in self._current_tasks:
            self._current_tasks.append(task_id)
        elif status in ['success', 'failed', 'timeout', 'cancelled']:
            if task_id in self._current_tasks:
                self._current_tasks.remove(task_id)
        
        if status == 'success':
            self._communication_stats.success_tasks += 1
        elif status == 'failed':
            self._communication_stats.failed_tasks += 1
        
        self._communication_stats.total_tasks = (
            self._communication_stats.success_tasks +
            self._communication_stats.failed_tasks
        )
    
    def increment_can_error(self) -> None:
        """增加CAN错误计数"""
        self._communication_stats.can_error_count += 1
    
    def increment_ethernet_error(self) -> None:
        """增加以太网错误计数"""
        self._communication_stats.ethernet_error_count += 1
    
    def get_communication_stats(self) -> CommunicationStats:
        """获取通信统计
        
        Returns:
            通信统计模型
        """
        return self._communication_stats
    
    def get_uptime(self) -> int:
        """获取运行时长
        
        Returns:
            运行时长（秒）
        """
        return int(time.time() - self._start_time)
    
    def is_running(self) -> bool:
        """检查是否正在运行
        
        Returns:
            正在运行返回True
        """
        return self._is_running
    
    def __repr__(self) -> str:
        return (f"StateManager(is_running={self._is_running}, "
                f"uptime={self.get_uptime()}, "
                f"current_tasks={len(self._current_tasks)})")
