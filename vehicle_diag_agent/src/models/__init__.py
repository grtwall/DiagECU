"""Data models for the vehicle diagnostic agent."""

from .task_models import (
    TaskType, TaskPriority, TaskStatus, CommunicationType,
    ECUInfo, TaskCommand, FlashTaskCommand, TaskResult, FlashProgress
)
from .state_models import (
    OnlineStatus, InterfaceStatus,
    HardwareStatus, CommunicationStats, DeviceStatus
)
from .alert_models import EventType, Severity, AlertEvent
from .protocol_models import MemoryBlock, DTCInfo

__all__ = [
    # Task models
    'TaskType', 'TaskPriority', 'TaskStatus', 'CommunicationType',
    'ECUInfo', 'TaskCommand', 'FlashTaskCommand', 'TaskResult', 'FlashProgress',
    # State models
    'OnlineStatus', 'InterfaceStatus',
    'HardwareStatus', 'CommunicationStats', 'DeviceStatus',
    # Alert models
    'EventType', 'Severity', 'AlertEvent',
    # Protocol models
    'MemoryBlock', 'DTCInfo'
]
