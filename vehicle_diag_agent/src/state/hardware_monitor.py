"""Hardware monitor for system resource monitoring."""

import psutil
from typing import Dict, Any


class HardwareMonitor:
    """硬件资源监控
    
    使用psutil库监控CPU、内存、磁盘、网络等系统资源。
    """
    
    @staticmethod
    def get_cpu_usage() -> float:
        """获取CPU使用率
        
        Returns:
            CPU使用率百分比（0-100）
        """
        return psutil.cpu_percent(interval=0.1)
    
    @staticmethod
    def get_cpu_count() -> int:
        """获取CPU核心数
        
        Returns:
            CPU核心数
        """
        return psutil.cpu_count()
    
    @staticmethod
    def get_memory_usage() -> Dict[str, Any]:
        """获取内存使用情况
        
        Returns:
            包含total、used、available、percent的字典
        """
        mem = psutil.virtual_memory()
        return {
            'total': mem.total,
            'used': mem.used,
            'available': mem.available,
            'percent': mem.percent
        }
    
    @staticmethod
    def get_swap_usage() -> Dict[str, Any]:
        """获取交换分区使用情况
        
        Returns:
            包含total、used、percent的字典
        """
        swap = psutil.swap_memory()
        return {
            'total': swap.total,
            'used': swap.used,
            'percent': swap.percent
        }
    
    @staticmethod
    def get_disk_usage(path: str = '/') -> Dict[str, Any]:
        """获取磁盘使用情况
        
        Args:
            path: 磁盘路径，默认为根目录
        
        Returns:
            包含total、used、free、percent的字典
        """
        try:
            disk = psutil.disk_usage(path)
            return {
                'total': disk.total,
                'used': disk.used,
                'free': disk.free,
                'percent': disk.percent
            }
        except Exception:
            return {
                'total': 0,
                'used': 0,
                'free': 0,
                'percent': 0
            }
    
    @staticmethod
    def get_disk_io() -> Dict[str, Any]:
        """获取磁盘IO统计
        
        Returns:
            包含read_bytes、write_bytes等的字典
        """
        try:
            io = psutil.disk_io_counters()
            if io:
                return {
                    'read_bytes': io.read_bytes,
                    'write_bytes': io.write_bytes,
                    'read_count': io.read_count,
                    'write_count': io.write_count
                }
        except Exception:
            pass
        
        return {
            'read_bytes': 0,
            'write_bytes': 0,
            'read_count': 0,
            'write_count': 0
        }
    
    @staticmethod
    def get_network_stats() -> Dict[str, Any]:
        """获取网络统计信息
        
        Returns:
            包含bytes_sent、bytes_recv、errors等的字典
        """
        try:
            net = psutil.net_io_counters()
            if net:
                return {
                    'bytes_sent': net.bytes_sent,
                    'bytes_recv': net.bytes_recv,
                    'packets_sent': net.packets_sent,
                    'packets_recv': net.packets_recv,
                    'errin': net.errin,
                    'errout': net.errout,
                    'dropin': net.dropin,
                    'dropout': net.dropout
                }
        except Exception:
            pass
        
        return {
            'bytes_sent': 0,
            'bytes_recv': 0,
            'packets_sent': 0,
            'packets_recv': 0,
            'errin': 0,
            'errout': 0,
            'dropin': 0,
            'dropout': 0
        }
    
    @staticmethod
    def get_network_connections() -> int:
        """获取网络连接数
        
        Returns:
            网络连接数
        """
        try:
            connections = psutil.net_connections()
            return len(connections) if connections else 0
        except Exception:
            return 0
    
    @staticmethod
    def get_process_count() -> int:
        """获取进程数
        
        Returns:
            进程数
        """
        try:
            return len(psutil.pids())
        except Exception:
            return 0
    
    @staticmethod
    def get_boot_time() -> float:
        """获取系统启动时间
        
        Returns:
            启动时间戳
        """
        return psutil.boot_time()
    
    @staticmethod
    def get_uptime() -> float:
        """获取系统运行时长
        
        Returns:
            运行时长（秒）
        """
        import time
        return time.time() - psutil.boot_time()
    
    @classmethod
    def get_all_stats(cls) -> Dict[str, Any]:
        """获取所有统计信息
        
        Returns:
            包含所有统计信息的字典
        """
        return {
            'cpu': {
                'usage': cls.get_cpu_usage(),
                'count': cls.get_cpu_count()
            },
            'memory': cls.get_memory_usage(),
            'swap': cls.get_swap_usage(),
            'disk': {
                'usage': cls.get_disk_usage(),
                'io': cls.get_disk_io()
            },
            'network': {
                'stats': cls.get_network_stats(),
                'connections': cls.get_network_connections()
            },
            'process_count': cls.get_process_count(),
            'uptime': cls.get_uptime()
        }
    
    def __repr__(self) -> str:
        return "HardwareMonitor()"
