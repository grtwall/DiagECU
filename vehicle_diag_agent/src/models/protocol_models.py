"""Protocol-related data models."""

from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class MemoryBlock(BaseModel):
    """内存块模型"""
    address: int = Field(..., description="起始地址", ge=0)
    data: bytes = Field(..., description="数据字节")
    checksum: Optional[str] = Field(None, description="校验和")
    
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    @property
    def size(self) -> int:
        """获取数据大小
        
        Returns:
            数据字节数
        """
        return len(self.data)


class DTCInfo(BaseModel):
    """DTC信息模型"""
    dtc_code: str = Field(..., description="DTC码")
    status: int = Field(..., description="状态字节", ge=0, le=255)
    occurrence_count: int = Field(0, description="发生次数", ge=0)
    description: Optional[str] = Field(None, description="故障描述")
    
    @property
    def is_test_failed(self) -> bool:
        """是否测试失败
        
        Returns:
            测试失败返回True
        """
        return bool(self.status & 0x01)
    
    @property
    def is_confirmed(self) -> bool:
        """是否已确认
        
        Returns:
            已确认返回True
        """
        return bool(self.status & 0x08)
    
    @property
    def is_pending(self) -> bool:
        """是否待确认
        
        Returns:
            待确认返回True
        """
        return bool(self.status & 0x04)
