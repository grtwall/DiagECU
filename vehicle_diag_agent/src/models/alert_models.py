"""Alert-related data models."""

from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class EventType(str, Enum):
    """事件类型枚举"""
    HARDWARE_FAULT = "hardware_fault"
    COMMUNICATION_ERROR = "communication_error"
    TASK_FAILED = "task_failed"
    RESOURCE_WARNING = "resource_warning"


class Severity(str, Enum):
    """严重程度枚举"""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class AlertEvent(BaseModel):
    """告警事件模型"""
    event_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="事件ID"
    )
    event_type: EventType = Field(..., description="事件类型")
    severity: Severity = Field(..., description="严重程度")
    source: str = Field(..., description="告警来源")
    message: str = Field(..., description="告警描述")
    details: Optional[Dict[str, Any]] = Field(None, description="告警详情")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="时间戳"
    )
