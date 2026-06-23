"""State-related data models."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class OnlineStatus(str, Enum):
    """在线状态枚举"""
    ONLINE = "online"
    OFFLINE = "offline"
    BUSY = "busy"


class InterfaceStatus(str, Enum):
    """接口状态枚举"""
    OK = "ok"
    ERROR = "error"
    UNAVAILABLE = "unavailable"


class HardwareStatus(BaseModel):
    """硬件状态模型"""
    can_interface: InterfaceStatus = Field(..., description="CAN接口状态")
    ethernet_interface: InterfaceStatus = Field(..., description="以太网接口状态")
    cpu_usage: float = Field(..., description="CPU使用率", ge=0, le=100)
    memory_usage: float = Field(..., description="内存使用率", ge=0, le=100)
    disk_usage: float = Field(..., description="磁盘使用率", ge=0, le=100)


class CommunicationStats(BaseModel):
    """通信统计模型"""
    can_error_count: int = Field(0, description="CAN错误计数", ge=0)
    ethernet_error_count: int = Field(0, description="以太网错误计数", ge=0)
    total_tasks: int = Field(0, description="总任务数", ge=0)
    success_tasks: int = Field(0, description="成功任务数", ge=0)
    failed_tasks: int = Field(0, description="失败任务数", ge=0)


class DeviceStatus(BaseModel):
    """设备状态模型"""
    device_id: str = Field(..., description="设备ID")
    online_status: OnlineStatus = Field(..., description="在线状态")
    current_tasks: List[str] = Field(
        default_factory=list,
        description="当前任务列表"
    )
    hardware_status: HardwareStatus = Field(..., description="硬件状态")
    communication_stats: CommunicationStats = Field(..., description="通信统计")
    uptime: int = Field(..., description="运行时长（秒）", ge=0)
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="时间戳"
    )
