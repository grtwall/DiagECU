"""Audit logger for operation auditing."""

import os
import json
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path


class AuditLogger:
    """操作审计日志记录器
    
    记录诊断操作和刷写操作的审计日志，
    包括操作类型、任务ID、ECU标识、操作结果等信息。
    """
    
    def __init__(self, log_dir: str = './logs/audit'):
        """初始化审计日志记录器
        
        Args:
            log_dir: 审计日志目录
        """
        self.log_dir = log_dir
        
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    def log_operation(self,
                     operation: str,
                     task_id: Optional[str] = None,
                     ecu_id: Optional[int] = None,
                     ecu_name: Optional[str] = None,
                     user: Optional[str] = None,
                     result: Optional[str] = None,
                     details: Optional[Dict[str, Any]] = None) -> None:
        """记录操作审计日志
        
        Args:
            operation: 操作类型（如diagnose、flash、read_dtc、clear_dtc等）
            task_id: 任务ID
            ecu_id: ECU标识（CAN ID或IP地址）
            ecu_name: ECU名称
            user: 操作用户
            result: 操作结果（success、failed、timeout等）
            details: 操作详情（可选）
        """
        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'operation': operation,
            'task_id': task_id,
            'ecu_id': ecu_id,
            'ecu_name': ecu_name,
            'user': user,
            'result': result,
            'details': details or {}
        }
        
        log_file = self._get_log_file()
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
    
    def log_diagnose(self,
                     task_id: str,
                     ecu_id: int,
                     service_id: int,
                     result: str,
                     data_size: Optional[int] = None,
                     error_code: Optional[str] = None) -> None:
        """记录诊断操作日志
        
        Args:
            task_id: 任务ID
            ecu_id: ECU标识
            service_id: 诊断服务ID
            result: 操作结果
            data_size: 数据大小（字节）
            error_code: 错误码
        """
        self.log_operation(
            operation='diagnose',
            task_id=task_id,
            ecu_id=ecu_id,
            result=result,
            details={
                'service_id': hex(service_id),
                'data_size': data_size,
                'error_code': error_code
            }
        )
    
    def log_flash(self,
                  task_id: str,
                  ecu_id: int,
                  ecu_name: str,
                  file_format: str,
                  file_size: int,
                  result: str,
                  duration: Optional[float] = None,
                  error_code: Optional[str] = None) -> None:
        """记录刷写操作日志
        
        Args:
            task_id: 任务ID
            ecu_id: ECU标识
            ecu_name: ECU名称
            file_format: 刷写文件格式
            file_size: 文件大小（字节）
            result: 操作结果
            duration: 操作耗时（秒）
            error_code: 错误码
        """
        self.log_operation(
            operation='flash',
            task_id=task_id,
            ecu_id=ecu_id,
            ecu_name=ecu_name,
            result=result,
            details={
                'file_format': file_format,
                'file_size': file_size,
                'duration': duration,
                'error_code': error_code
            }
        )
    
    def log_security_access(self,
                           ecu_id: int,
                           level: int,
                           result: str,
                           error_code: Optional[str] = None) -> None:
        """记录安全访问日志
        
        Args:
            ecu_id: ECU标识
            level: 安全等级
            result: 操作结果
            error_code: 错误码
        """
        self.log_operation(
            operation='security_access',
            ecu_id=ecu_id,
            result=result,
            details={
                'level': level,
                'error_code': error_code
            }
        )
    
    def log_session_change(self,
                          ecu_id: int,
                          session_type: int,
                          result: str) -> None:
        """记录会话切换日志
        
        Args:
            ecu_id: ECU标识
            session_type: 会话类型
            result: 操作结果
        """
        self.log_operation(
            operation='session_change',
            ecu_id=ecu_id,
            result=result,
            details={
                'session_type': hex(session_type)
            }
        )
    
    def _get_log_file(self) -> str:
        """获取当前日志文件路径
        
        按日期分割日志文件
        
        Returns:
            日志文件路径
        """
        date_str = datetime.utcnow().strftime('%Y-%m-%d')
        return os.path.join(self.log_dir, f'audit_{date_str}.log')
    
    def get_recent_logs(self, count: int = 100) -> list:
        """获取最近的审计日志
        
        Args:
            count: 获取的日志数量
        
        Returns:
            日志条目列表
        """
        log_file = self._get_log_file()
        
        if not os.path.exists(log_file):
            return []
        
        logs = []
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines[-count:]:
                try:
                    logs.append(json.loads(line.strip()))
                except json.JSONDecodeError:
                    continue
        
        return logs
    
    def __repr__(self) -> str:
        return f"AuditLogger(log_dir='{self.log_dir}')"
