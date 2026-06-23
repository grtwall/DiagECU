"""Task-related data models."""

from enum import Enum
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
import uuid


class TaskType(str, Enum):
    """任务类型枚举"""
    DIAGNOSE = "diagnose"
    FLASH = "flash"
    CONFIG = "config"


class TaskPriority(str, Enum):
    """任务优先级枚举"""
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class CommunicationType(str, Enum):
    """通信类型枚举"""
    CAN = "can"
    ETHERNET = "ethernet"


class ECUInfo(BaseModel):
    """ECU信息模型"""
    name: str = Field(..., description="ECU名称")
    can_id: Optional[int] = Field(None, description="CAN ID", ge=0, lt=0x800)
    ip_address: Optional[str] = Field(None, description="IP地址（DoIP）")
    description: Optional[str] = Field(None, description="ECU描述")
    
    @field_validator('can_id', mode='before')
    @classmethod
    def validate_can_id(cls, v):
        if v is not None and isinstance(v, str):
            return int(v, 16)
        return v


class TaskCommand(BaseModel):
    """任务指令模型"""
    task_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="任务ID"
    )
    task_type: TaskType = Field(..., description="任务类型")
    target_ecu: ECUInfo = Field(..., description="目标ECU")
    communication_type: CommunicationType = Field(..., description="通信类型")
    service_id: Optional[str] = Field(None, description="诊断服务ID（十六进制）")
    parameters: Optional[List[Any]] = Field(None, description="诊断参数")
    timeout: int = Field(10, description="超时时间（秒）", ge=1, le=300)
    priority: TaskPriority = Field(TaskPriority.NORMAL, description="优先级")
    
    @field_validator('service_id', mode='before')
    @classmethod
    def validate_service_id(cls, v):
        if v is not None and isinstance(v, str):
            if v.startswith('0x'):
                return v
            return f'0x{v}'
        return v
    
    def get_service_id_int(self) -> Optional[int]:
        """获取整数形式的service_id
        
        Returns:
            整数形式的service_id，如果未设置则返回None
        """
        if self.service_id:
            return int(self.service_id, 16)
        return None


class FlashTaskCommand(TaskCommand):
    """刷写任务指令模型"""
    file_url: Optional[str] = Field(None, description="刷写文件URL")
    file_data: Optional[str] = Field(None, description="刷写文件数据（Base64编码）")
    file_format: str = Field(..., description="文件格式", pattern="^(s19|hex|bin)$")
    file_checksum: str = Field(..., description="文件校验和（MD5或SHA256）")
    security_algorithm: Optional[str] = Field("default", description="安全算法标识")
    pre_program_steps: Optional[Dict[str, Any]] = Field(None, description="预编程步骤配置")
    post_program_steps: Optional[Dict[str, Any]] = Field(None, description="后编程步骤配置")
    
    @field_validator('task_type', mode='before')
    @classmethod
    def set_task_type(cls, v):
        return TaskType.FLASH


class TaskResult(BaseModel):
    """任务结果模型"""
    task_id: str = Field(..., description="任务ID")
    status: TaskStatus = Field(..., description="执行状态")
    error_code: Optional[str] = Field(None, description="错误码")
    error_message: Optional[str] = Field(None, description="错误描述")
    data: Optional[Any] = Field(None, description="诊断数据")
    execution_time: int = Field(..., description="执行耗时（毫秒）", ge=0)
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="时间戳"
    )


class FlashProgress(BaseModel):
    """刷写进度模型"""
    task_id: str = Field(..., description="任务ID")
    progress: int = Field(..., description="进度百分比", ge=0, le=100)
    status: str = Field(..., description="刷写状态")
    current_block: Optional[int] = Field(None, description="当前块序号")
    total_blocks: Optional[int] = Field(None, description="总块数")
    transfer_rate: Optional[float] = Field(None, description="传输速率（KB/s）", ge=0)
    estimated_time: Optional[int] = Field(None, description="预计剩余时间（秒）", ge=0)
    error_code: Optional[str] = Field(None, description="错误码")
    error_message: Optional[str] = Field(None, description="错误描述")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="时间戳"
    )
