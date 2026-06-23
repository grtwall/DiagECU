"""Configuration manager for device configuration."""

import os
from typing import Any, Dict, Optional
import yaml
from pathlib import Path


class ConfigManager:
    """设备配置管理器
    
    负责加载、更新和访问设备配置文件。
    支持YAML格式配置文件，支持点分隔符访问配置项。
    """
    
    def __init__(self, config_file: str = './config/device.yaml'):
        """初始化配置管理器
        
        Args:
            config_file: 配置文件路径，默认为./config/device.yaml
        """
        self.config_file = config_file
        self._config: Dict[str, Any] = {}
        self._loaded = False
    
    def load(self) -> Dict[str, Any]:
        """加载配置文件
        
        Returns:
            配置字典
        
        Raises:
            FileNotFoundError: 配置文件不存在
            yaml.YAMLError: YAML格式错误
        """
        if not os.path.exists(self.config_file):
            raise FileNotFoundError(f"Configuration file not found: {self.config_file}")
        
        with open(self.config_file, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f) or {}
        
        self._loaded = True
        return self._config
    
    def update(self, new_config: Dict[str, Any]) -> None:
        """更新配置（运行时动态更新）
        
        Args:
            new_config: 新配置字典，将合并到现有配置中
        """
        if not self._loaded:
            self.load()
        
        self._deep_update(self._config, new_config)
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项
        
        支持点分隔符访问嵌套配置项，如'server.url'
        
        Args:
            key: 配置键，支持点分隔符
            default: 默认值，当配置项不存在时返回
        
        Returns:
            配置值，不存在时返回default
        """
        if not self._loaded:
            self.load()
        
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """设置配置项
        
        支持点分隔符设置嵌套配置项
        
        Args:
            key: 配置键，支持点分隔符
            value: 配置值
        """
        if not self._loaded:
            self.load()
        
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self) -> None:
        """保存配置到文件
        
        将当前配置保存到配置文件
        """
        with open(self.config_file, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, default_flow_style=False, allow_unicode=True)
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有配置
        
        Returns:
            完整的配置字典
        """
        if not self._loaded:
            self.load()
        
        return self._config.copy()
    
    def reload(self) -> Dict[str, Any]:
        """重新加载配置文件
        
        Returns:
            重新加载的配置字典
        """
        self._loaded = False
        return self.load()
    
    def _deep_update(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        """深度更新字典
        
        递归合并source到target中
        
        Args:
            target: 目标字典
            source: 源字典
        """
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self._deep_update(target[key], value)
            else:
                target[key] = value
    
    def validate(self) -> bool:
        """验证配置完整性
        
        检查必需的配置项是否存在
        
        Returns:
            配置有效返回True，否则返回False
        """
        if not self._loaded:
            self.load()
        
        required_keys = [
            'server.url',
            'server.port',
            'server.device_id',
            'can.interface',
            'logging.level',
            'heartbeat.interval'
        ]
        
        for key in required_keys:
            if self.get(key) is None:
                return False
        
        return True
    
    def __repr__(self) -> str:
        return f"ConfigManager(config_file='{self.config_file}', loaded={self._loaded})"
