# 日志使用指南

本项目使用Python标准`logging`模块，提供简单的包装接口。

## 使用方法

### 方法1：使用Logger包装类（推荐）

```python
from src.logging import Logger

# 创建日志记录器
logger = Logger(
    name='my_module',
    level='INFO',
    log_dir='./logs'
)

# 记录日志
logger.debug("Debug message")
logger.info("Info message")
logger.warn("Warning message")
logger.error("Error message")
logger.exception("Exception message")  # 包含堆栈信息
```

### 方法2：直接使用标准logging（推荐）

```python
import logging
from src.logging import setup_logging

# 初始化日志配置（只需调用一次）
setup_logging(
    name='vehicle_diag_agent',
    level='INFO',
    log_dir='./logs'
)

# 获取标准Logger实例
logger = logging.getLogger('vehicle_diag_agent')

# 记录日志
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.exception("Exception message")
```

### 方法3：在子模块中使用

```python
import logging

# 直接获取已配置的Logger
logger = logging.getLogger('vehicle_diag_agent.my_module')

logger.info("Module message")
```

### 方法4：使用便捷函数

```python
from src.logging import get_logger

# 获取标准Logger实例
logger = get_logger('my_module')

logger.info("Message")
```

## 日志级别

- `DEBUG`: 调试信息
- `INFO`: 一般信息
- `WARNING`/`WARN`: 警告信息
- `ERROR`: 错误信息
- `CRITICAL`: 严重错误

## 日志格式

默认格式：
```
%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

示例输出：
```
2024-01-15 10:30:45,123 - vehicle_diag_agent - INFO - Server connected
```

## 日志文件

- 日志文件位置：`./logs/vehicle_diag_agent.log`
- 自动轮转：文件大小超过10MB时自动轮转
- 备份文件：保留最近5个备份文件

## 审计日志

审计日志单独存储，用于记录操作审计：

```python
from src.logging import AuditLogger

audit_logger = AuditLogger(log_dir='./logs/audit')

# 记录诊断操作审计
audit_logger.log_diagnose(
    task_id='task_001',
    ecu_id=0x7E0,
    service_id=0x22,
    result='success',
    data_size=128
)

# 记录刷写操作审计
audit_logger.log_flash(
    task_id='task_002',
    ecu_id=0x7E0,
    ecu_name='Engine ECU',
    file_format='s19',
    file_size=102400,
    result='success',
    duration=45.5
)
```

## 最佳实践

1. **模块级日志**：每个模块使用独立的Logger名称
   ```python
   logger = logging.getLogger('vehicle_diag_agent.vehicle')
   ```

2. **异常日志**：使用`exception()`记录异常（自动包含堆栈）
   ```python
   try:
       # ...
   except Exception as e:
       logger.exception(f"Failed to process: {e}")
   ```

3. **日志级别**：生产环境使用INFO，开发环境使用DEBUG
   ```python
   # 配置文件中设置
   logging:
     level: INFO  # 或 DEBUG
   ```

4. **结构化日志**：重要操作使用审计日志
   ```python
   audit_logger.log_operation(
       operation='security_access',
       ecu_id=0x7E0,
       result='success'
   )
   ```
