"""Logger module - wrapper for standard logging."""

import logging
import os
from logging.handlers import RotatingFileHandler
from typing import Optional


def setup_logging(name: str = 'vehicle_diag_agent',
                  level: str = 'INFO',
                  log_dir: str = './logs',
                  max_file_size: int = 10485760,
                  backup_count: int = 5,
                  format_str: Optional[str] = None) -> logging.Logger:
    """设置并返回标准logging.Logger实例
    
    Args:
        name: 日志记录器名称
        level: 日志级别（DEBUG、INFO、WARN、ERROR）
        log_dir: 日志文件目录
        max_file_size: 最大日志文件大小（字节），默认10MB
        backup_count: 备份文件数量，默认5
        format_str: 日志格式字符串
    
    Returns:
        标准logging.Logger实例
    """
    logger = logging.getLogger(name)
    
    if logger.handlers:
        return logger
    
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARN': logging.WARNING,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR
    }
    
    logger.setLevel(level_map.get(level.upper(), logging.INFO))
    
    if format_str is None:
        format_str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    formatter = logging.Formatter(format_str)
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, f'{name}.log')
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


class Logger:
    """日志记录器包装类
    
    直接使用标准logging模块，提供简化的接口。
    """
    
    def __init__(self, 
                 name: str = 'vehicle_diag_agent',
                 level: str = 'INFO',
                 log_dir: str = './logs',
                 max_file_size: int = 10485760,
                 backup_count: int = 5,
                 format_str: Optional[str] = None):
        """初始化日志记录器
        
        Args:
            name: 日志记录器名称
            level: 日志级别（DEBUG、INFO、WARN、ERROR）
            log_dir: 日志文件目录
            max_file_size: 最大日志文件大小（字节），默认10MB
            backup_count: 备份文件数量，默认5
            format_str: 日志格式字符串
        """
        self.name = name
        self._logger = setup_logging(
            name=name,
            level=level,
            log_dir=log_dir,
            max_file_size=max_file_size,
            backup_count=backup_count,
            format_str=format_str
        )
    
    def debug(self, msg: str, *args, **kwargs) -> None:
        """记录DEBUG级别日志"""
        self._logger.debug(msg, *args, **kwargs)
    
    def info(self, msg: str, *args, **kwargs) -> None:
        """记录INFO级别日志"""
        self._logger.info(msg, *args, **kwargs)
    
    def warn(self, msg: str, *args, **kwargs) -> None:
        """记录WARN级别日志"""
        self._logger.warning(msg, *args, **kwargs)
    
    def warning(self, msg: str, *args, **kwargs) -> None:
        """记录WARNING级别日志"""
        self._logger.warning(msg, *args, **kwargs)
    
    def error(self, msg: str, *args, **kwargs) -> None:
        """记录ERROR级别日志"""
        self._logger.error(msg, *args, **kwargs)
    
    def exception(self, msg: str, *args, **kwargs) -> None:
        """记录异常日志（包含堆栈信息）"""
        self._logger.exception(msg, *args, **kwargs)
    
    def critical(self, msg: str, *args, **kwargs) -> None:
        """记录CRITICAL级别日志"""
        self._logger.critical(msg, *args, **kwargs)
    
    def set_level(self, level: str) -> None:
        """设置日志级别
        
        Args:
            level: 日志级别（DEBUG、INFO、WARN、ERROR）
        """
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARN': logging.WARNING,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        self._logger.setLevel(level_map.get(level.upper(), logging.INFO))
    
    def get_logger(self) -> logging.Logger:
        """获取标准logging.Logger实例
        
        Returns:
            标准logging.Logger实例
        """
        return self._logger
    
    def __repr__(self) -> str:
        return f"Logger(name='{self.name}')"
