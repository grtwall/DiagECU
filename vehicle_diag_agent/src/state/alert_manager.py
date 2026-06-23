"""Alert manager for reporting alerts to server."""

import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
import uuid
from ..communication.server_client import ServerClient
from ..models.alert_models import EventType, Severity, AlertEvent


class AlertManager:
    """告警事件管理
    
    检测和上报硬件故障、通信异常、资源不足等告警事件。
    """
    
    def __init__(self, server_client: ServerClient):
        """初始化告警管理器
        
        Args:
            server_client: 服务器客户端实例
        """
        self.server_client = server_client
        self._alert_history: list = []
        self._max_history = 100
    
    async def report_alert(self,
                          event_type: EventType,
                          severity: Severity,
                          source: str,
                          message: str,
                          details: Optional[Dict[str, Any]] = None) -> str:
        """上报告警事件
        
        Args:
            event_type: 事件类型
            severity: 严重程度
            source: 告警来源
            message: 告警描述
            details: 告警详情
        
        Returns:
            事件ID
        """
        event_id = str(uuid.uuid4())
        
        alert = AlertEvent(
            event_id=event_id,
            event_type=event_type,
            severity=severity,
            source=source,
            message=message,
            details=details
        )
        
        self._alert_history.append(alert.dict())
        if len(self._alert_history) > self._max_history:
            self._alert_history.pop(0)
        
        try:
            await self.server_client.report_alert(alert.dict())
        except Exception:
            pass
        
        return event_id
    
    async def report_hardware_fault(self,
                                   source: str,
                                   message: str,
                                   details: Optional[Dict[str, Any]] = None) -> str:
        """上报硬件故障
        
        Args:
            source: 故障来源
            message: 故障描述
            details: 故障详情
        
        Returns:
            事件ID
        """
        return await self.report_alert(
            event_type=EventType.HARDWARE_FAULT,
            severity=Severity.CRITICAL,
            source=source,
            message=message,
            details=details
        )
    
    async def report_communication_error(self,
                                        source: str,
                                        message: str,
                                        severity: Severity = Severity.WARNING,
                                        details: Optional[Dict[str, Any]] = None) -> str:
        """上报通信错误
        
        Args:
            source: 错误来源
            message: 错误描述
            severity: 严重程度
            details: 错误详情
        
        Returns:
            事件ID
        """
        return await self.report_alert(
            event_type=EventType.COMMUNICATION_ERROR,
            severity=severity,
            source=source,
            message=message,
            details=details
        )
    
    async def report_task_failed(self,
                                source: str,
                                message: str,
                                details: Optional[Dict[str, Any]] = None) -> str:
        """上报任务失败
        
        Args:
            source: 失败来源
            message: 失败描述
            details: 失败详情
        
        Returns:
            事件ID
        """
        return await self.report_alert(
            event_type=EventType.TASK_FAILED,
            severity=Severity.WARNING,
            source=source,
            message=message,
            details=details
        )
    
    async def report_resource_warning(self,
                                     source: str,
                                     message: str,
                                     details: Optional[Dict[str, Any]] = None) -> str:
        """上报资源警告
        
        Args:
            source: 警告来源
            message: 警告描述
            details: 警告详情
        
        Returns:
            事件ID
        """
        return await self.report_alert(
            event_type=EventType.RESOURCE_WARNING,
            severity=Severity.WARNING,
            source=source,
            message=message,
            details=details
        )
    
    def get_alert_history(self, count: int = 10) -> list:
        """获取最近的告警历史
        
        Args:
            count: 获取数量
        
        Returns:
            告警列表
        """
        return self._alert_history[-count:]
    
    def clear_alert_history(self) -> None:
        """清空告警历史"""
        self._alert_history.clear()
    
    def __repr__(self) -> str:
        return f"AlertManager(history_count={len(self._alert_history)})"
