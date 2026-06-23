"""Logging and audit module."""

import logging
from .logger import Logger, setup_logging
from .audit_logger import AuditLogger

__all__ = ['Logger', 'AuditLogger', 'setup_logging', 'get_logger']


def get_logger(name: str = 'vehicle_diag_agent') -> logging.Logger:
    """获取标准logging.Logger实例
    
    Args:
        name: 日志记录器名称
    
    Returns:
        标准logging.Logger实例
    """
    return logging.getLogger(name)
