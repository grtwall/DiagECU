# 生产环境诊断任务实现指南

## 架构概述

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│  Web服务器  │ ◄─────► │ Linux诊断代理 │ ◄─────► │   车辆ECU   │
│             │   任务   │              │  UDS/DoIP│             │
└─────────────┘   结果   └──────────────┘         └─────────────┘
```

## 诊断任务流程

### 1. Web服务器发送任务

```json
{
  "task_id": "task-20240117-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineControlUnit",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x22",
  "parameters": ["0xF187"],
  "timeout": 10,
  "priority": "normal"
}
```

### 2. 诊断代理处理流程

```
接收任务 → 验证参数 → 建立连接 → 执行UDS服务 → 返回结果
```

## 常见诊断场景

### 场景1: 读取车辆识别码(VIN)

**任务定义:**
```json
{
  "task_id": "read-vin-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "BCM",
    "can_id": "0x720"
  },
  "communication_type": "can",
  "service_id": "0x22",
  "parameters": ["0xF187"],
  "timeout": 5
}
```

**执行过程:**
```python
# UDS服务: ReadDataByIdentifier (0x22)
# DID: 0xF187 (VIN)
# 请求: 22 F1 87
# 响应: 62 F1 87 <VIN数据>
```

### 场景2: 读取DTC(诊断故障码)

**任务定义:**
```json
{
  "task_id": "read-dtc-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x19",
  "parameters": ["0x02", "0xFF"],
  "timeout": 5
}
```

**执行过程:**
```python
# UDS服务: ReadDTCInformation (0x19)
# 子功能: 0x02 (reportDTCByStatusMask)
# 状态掩码: 0xFF (所有DTC)
# 请求: 19 02 FF
# 响应: 59 02 FF <DTC数量> <DTC列表>
```

### 场景3: 清除DTC

**任务定义:**
```json
{
  "task_id": "clear-dtc-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x14",
  "parameters": ["0xFF", "0xFF", "0xFF"],
  "timeout": 5
}
```

### 场景4: 安全访问(解锁ECU)

**任务定义:**
```json
{
  "task_id": "security-access-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x27",
  "parameters": ["0x01"],
  "timeout": 5
}
```

**执行过程:**
```python
# 步骤1: 请求种子
# 请求: 27 01
# 响应: 67 01 <种子>

# 步骤2: 发送密钥
# 密钥 = 安全算法(种子)
# 请求: 27 02 <密钥>
# 响应: 67 02 (成功)
```

### 场景5: 切换诊断会话

**任务定义:**
```json
{
  "task_id": "change-session-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x10",
  "parameters": ["0x03"],
  "timeout": 2
}
```

**会话类型:**
- `0x01`: 默认会话
- `0x02`: 编程会话
- `0x03`: 扩展诊断会话
- `0x04`: 安全系统访问会话

### 场景6: 读取ECU软件版本

**任务定义:**
```json
{
  "task_id": "read-sw-version-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x22",
  "parameters": ["0xF180"],
  "timeout": 5
}
```

### 场景7: 执行例程(如擦除内存)

**任务定义:**
```json
{
  "task_id": "routine-erase-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "service_id": "0x31",
  "parameters": ["0x01", "0xFF", "0x00"],
  "timeout": 30
}
```

**例程控制类型:**
- `0x01`: 开始例程
- `0x02`: 请求结果
- `0x03`: 停止例程

## 软件刷写任务

### 完整刷写流程

```json
{
  "task_id": "flash-ecu-001",
  "task_type": "flash",
  "target_ecu": {
    "name": "EngineECU",
    "can_id": "0x7E0"
  },
  "communication_type": "can",
  "file_url": "http://server/firmware/engine_v2.bin",
  "file_format": "bin",
  "file_checksum": "a1b2c3d4e5f6...",
  "security_algorithm": "default",
  "pre_program_steps": {
    "change_session": "0x02",
    "security_access": "0x01",
    "erase_memory": true
  },
  "post_program_steps": {
    "verify_checksum": true,
    "reset_ecu": true
  },
  "timeout": 300
}
```

**刷写步骤:**
```
1. 切换到编程会话 (0x10 0x02)
2. 安全访问解锁 (0x27)
3. 擦除内存 (0x31)
4. 请求下载 (0x34)
5. 传输数据 (0x36) [循环]
6. 请求传输退出 (0x37)
7. 校验完整性 (0x31)
8. 重启ECU (0x11)
```

## DoIP诊断任务

### 通过以太网诊断

```json
{
  "task_id": "doip-diagnose-001",
  "task_type": "diagnose",
  "target_ecu": {
    "name": "Gateway",
    "ip_address": "192.168.1.100"
  },
  "communication_type": "ethernet",
  "service_id": "0x22",
  "parameters": ["0xF187"],
  "timeout": 10
}
```

## 任务结果格式

### 成功结果

```json
{
  "task_id": "read-vin-001",
  "status": "success",
  "data": {
    "did": "0xF187",
    "value": "LSVAM2180E2123456"
  },
  "execution_time": 125,
  "timestamp": "2024-01-17T10:30:00Z"
}
```

### 失败结果

```json
{
  "task_id": "read-vin-001",
  "status": "failed",
  "error_code": "NRC_22",
  "error_message": "Conditions Not Correct",
  "execution_time": 50,
  "timestamp": "2024-01-17T10:30:00Z"
}
```

### 超时结果

```json
{
  "task_id": "read-vin-001",
  "status": "timeout",
  "error_code": "TIMEOUT",
  "error_message": "Task execution timeout",
  "execution_time": 10000,
  "timestamp": "2024-01-17T10:30:00Z"
}
```

## UDS负响应码(NRC)

| NRC  | 描述                    | 解决方案                |
|------|------------------------|------------------------|
| 0x10 | General Reject         | 检查请求格式            |
| 0x11 | Service Not Supported  | 检查服务ID              |
| 0x12 | Sub-Function Not Supported | 检查子功能          |
| 0x13 | Incorrect Message Length | 检查参数长度          |
| 0x22 | Conditions Not Correct | 检查前置条件            |
| 0x31 | Request Out Of Range   | 检查参数范围            |
| 0x33 | Security Access Denied | 需要安全访问            |
| 0x72 | General Programming Failure | 刷写失败          |

## 最佳实践

### 1. 任务优先级管理

```python
# 高优先级: 安全相关、紧急诊断
{
  "priority": "high",
  "task_type": "diagnose",
  "service_id": "0x19"  # 读取DTC
}

# 普通优先级: 常规诊断
{
  "priority": "normal",
  "task_type": "diagnose",
  "service_id": "0x22"  # 读取数据
}

# 低优先级: 批量数据读取
{
  "priority": "low",
  "task_type": "diagnose",
  "service_id": "0x22"
}
```

### 2. 超时设置

```python
# 快速服务: 2-5秒
"timeout": 2  # 会话控制、安全访问

# 普通服务: 5-10秒
"timeout": 5  # 读取数据、DTC

# 长时间服务: 30-60秒
"timeout": 30  # 例程控制、擦除

# 刷写任务: 300秒+
"timeout": 300  # 软件刷写
```

### 3. 错误重试策略

```python
# 在任务引擎中实现重试
max_retries = 3
retry_delay = 1  # 秒

for attempt in range(max_retries):
    try:
        result = await execute_task(task)
        return result
    except TimeoutError:
        if attempt < max_retries - 1:
            await asyncio.sleep(retry_delay * (attempt + 1))
        else:
            raise
```

### 4. 批量诊断任务

```python
# 读取多个DID
tasks = [
    {"service_id": "0x22", "parameters": ["0xF180"]},  # 软件版本
    {"service_id": "0x22", "parameters": ["0xF187"]},  # VIN
    {"service_id": "0x22", "parameters": ["0xF18A"]},  # 硬件版本
]

results = await asyncio.gather(*[
    execute_diagnose_task(task) for task in tasks
])
```

## 监控与日志

### 任务审计日志

```
2024-01-17 10:30:00 [INFO] Task started: read-vin-001
2024-01-17 10:30:00 [INFO] Communication: send CAN 0x7E0 [22 F1 87]
2024-01-17 10:30:00 [INFO] Communication: recv CAN 0x7E8 [62 F1 87 ...]
2024-01-17 10:30:00 [INFO] Task completed: read-vin-001, time=125ms
```

### 性能指标

```python
# 任务统计
{
  "total_tasks": 1000,
  "success_tasks": 950,
  "failed_tasks": 30,
  "timeout_tasks": 20,
  "avg_execution_time": 150,  # ms
  "success_rate": 0.95
}
```

## 安全考虑

### 1. 安全访问算法

```python
# 自定义安全算法
def custom_security_algo(seed: bytes, params: dict) -> bytes:
    """ECU特定的种子-密钥算法"""
    # 示例: XOR + 移位
    key = bytearray(seed)
    secret = params.get('secret_key', b'\x12\x34\x56\x78')
    
    for i in range(len(key)):
        key[i] = (seed[i] ^ secret[i % len(secret)]) & 0xFF
        key[i] = ((key[i] << 1) | (key[i] >> 7)) & 0xFF
    
    return bytes(key)
```

### 2. 访问控制

```python
# 在配置中限制可执行的服务
allowed_services = [
    0x10,  # 会话控制
    0x22,  # 读数据
    0x19,  # 读DTC
    # 0x2E,  # 禁止写数据
    # 0x14,  # 禁止清除DTC
]
```

### 3. 速率限制

```python
# 防止过度请求
rate_limiter = {
    "max_requests_per_second": 10,
    "max_concurrent_tasks": 3,
    "burst_limit": 20
}
```

## 故障排查

### 问题1: 任务超时

**原因:**
- ECU响应慢
- CAN总线负载高
- 网络延迟(DoIP)

**解决:**
```json
{
  "timeout": 20,  # 增加超时时间
  "priority": "high"  # 提高优先级
}
```

### 问题2: 安全访问失败

**原因:**
- 安全算法不匹配
- 会话状态不正确
- 种子-密钥参数错误

**解决:**
```python
# 检查会话状态
await change_session(0x03)  # 扩展诊断会话

# 验证安全算法
test_seed = b'\x12\x34\x56\x78'
expected_key = b'\xAB\xCD\xEF\x12'
actual_key = security_algo(test_seed, params)
assert actual_key == expected_key
```

### 问题3: NRC 0x22 (Conditions Not Correct)

**原因:**
- 前置条件未满足
- 需要先执行其他服务

**解决:**
```python
# 正确的服务序列
await change_session(0x03)       # 1. 切换会话
await security_access(0x01)       # 2. 安全访问
result = await read_data(0xF190)  # 3. 读取数据
```
