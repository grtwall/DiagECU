# 生产环境诊断任务实现 - 完整指南

## 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         Web服务器                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ 用户界面  │  │ REST API │  │任务调度器│  │ WebSocket│       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└───────────────────────────┬─────────────────────────────────────┘
                            │ TCP/TLS
                            │ JSON-RPC
┌───────────────────────────┴─────────────────────────────────────┐
│                    Linux诊断代理                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │服务器客户端│  │ 任务引擎 │  │状态管理器│  │心跳管理器│       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                     │
│  │车辆通信器│  │CAN/DoIP连接│  │日志审计│                     │
│  └──────────┘  └──────────┘  └──────────┘                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │ UDS/ISO-TP
                            │ DoIP
┌───────────────────────────┴─────────────────────────────────────┐
│                        车辆ECU                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │ EngineECU│  │   BCM    │  │   ABS    │  ...                 │
│  └──────────┘  └──────────┘  └──────────┘                      │
└─────────────────────────────────────────────────────────────────┘
```

## 实现步骤

### 步骤1: 部署Linux诊断代理

```bash
# 1. 安装系统依赖
sudo apt-get update
sudo apt-get install -y python3.8 python3-pip can-utils

# 2. 配置SocketCAN
sudo modprobe can
sudo modprobe can_raw
sudo ip link set can0 type can bitrate 500000
sudo ip link set up can0

# 3. 安装Python依赖
cd vehicle_diag_agent
pip install -r requirements.txt

# 4. 配置设备
cp config/device.yaml.template config/device.yaml
# 编辑配置文件，设置服务器地址、CAN接口等

# 5. 启动代理
python main.py
```

### 步骤2: Web服务器发送诊断任务

#### 方式A: REST API

```python
import requests

# 创建诊断任务
response = requests.post(
    'http://server/api/v1/devices/device_001/tasks',
    json={
        "task_type": "diagnose",
        "target_ecu": {
            "name": "EngineECU",
            "can_id": "0x7e0"
        },
        "communication_type": "can",
        "service_id": "0x22",
        "parameters": ["0xF187"],
        "timeout": 10,
        "priority": "normal"
    }
)

task_id = response.json()['task_id']

# 查询任务状态
status = requests.get(
    f'http://server/api/v1/devices/device_001/tasks/{task_id}'
).json()

# 获取任务结果
result = requests.get(
    f'http://server/api/v1/devices/device_001/tasks/{task_id}/result'
).json()
```

#### 方式B: WebSocket实时通信

```javascript
// 前端JavaScript
const ws = new WebSocket('ws://server/api/v1/devices/device_001/events');

ws.onopen = () => {
    // 发送诊断任务
    ws.send(JSON.stringify({
        type: 'create_task',
        data: {
            task_type: 'diagnose',
            target_ecu: {name: 'EngineECU', can_id: '0x7e0'},
            service_id: '0x22',
            parameters: ['0xF187']
        }
    }));
};

ws.onmessage = (event) => {
    const message = JSON.parse(event.data);
    
    switch(message.type) {
        case 'task_created':
            console.log('任务已创建:', message.data.task_id);
            break;
        case 'task_completed':
            console.log('任务完成:', message.data);
            break;
        case 'task_failed':
            console.error('任务失败:', message.data.error_message);
            break;
    }
};
```

### 步骤3: 诊断代理处理任务

任务处理流程：

```
1. 接收任务 (ServerClient.receive_task)
   ↓
2. 加入任务队列 (TaskQueue.put)
   ↓
3. 任务引擎调度 (TaskEngine._task_loop)
   ↓
4. 执行诊断服务 (TaskEngine._execute_diagnose_task)
   ↓
5. 调用CAN/DoIP连接 (CANConnection/DoIPConnection)
   ↓
6. 发送UDS请求 (Client.change_session/read_data_by_identifier等)
   ↓
7. 接收ECU响应
   ↓
8. 返回结果 (ServerClient.report_result)
```

## 常见诊断场景实现

### 场景1: 完整的ECU诊断流程

```python
# Web服务器端
async def full_ecu_diagnosis(device_id: str, ecu_can_id: int):
    """完整的ECU诊断流程"""
    
    results = {}
    
    # 1. 切换到扩展诊断会话
    task1 = create_task(
        service_id="0x10",
        parameters=["0x03"]
    )
    results['session'] = await execute_task(device_id, task1)
    
    # 2. 读取ECU信息
    tasks = [
        create_task(service_id="0x22", parameters=["0xF180"]),  # 软件版本
        create_task(service_id="0x22", parameters=["0xF187"]),  # VIN
        create_task(service_id="0x22", parameters=["0xF18A"]),  # 硬件版本
    ]
    results['info'] = await execute_batch(device_id, tasks)
    
    # 3. 读取DTC
    task3 = create_task(
        service_id="0x19",
        parameters=["0x02", "0xFF"]
    )
    results['dtc'] = await execute_task(device_id, task3)
    
    # 4. 读取实时数据
    task4 = create_task(
        service_id="0x22",
        parameters=["0xF190"]  # 当前传感器数据
    )
    results['live_data'] = await execute_task(device_id, task4)
    
    return results
```

### 场景2: 安全访问+数据写入

```python
async def secure_write_data(device_id: str, did: int, data: bytes):
    """需要安全访问的数据写入"""
    
    # 1. 切换到编程会话
    await execute_task(device_id, {
        "service_id": "0x10",
        "parameters": ["0x02"]
    })
    
    # 2. 安全访问解锁
    await execute_task(device_id, {
        "service_id": "0x27",
        "parameters": ["0x01"]
    })
    
    # 3. 写入数据
    result = await execute_task(device_id, {
        "service_id": "0x2E",
        "parameters": [hex(did), data.hex()]
    })
    
    # 4. 验证写入
    read_result = await execute_task(device_id, {
        "service_id": "0x22",
        "parameters": [hex(did)]
    })
    
    if read_result['data']['value'] == data.decode():
        return {"success": True}
    else:
        return {"success": False, "error": "验证失败"}
```

### 场景3: ECU软件刷写

```python
async def flash_ecu(device_id: str, firmware_url: str):
    """ECU软件刷写完整流程"""
    
    # 1. 创建刷写任务
    task = {
        "task_type": "flash",
        "target_ecu": {"name": "EngineECU", "can_id": "0x7e0"},
        "file_url": firmware_url,
        "file_format": "bin",
        "file_checksum": calculate_checksum(firmware_url),
        "pre_program_steps": {
            "change_session": "0x02",
            "security_access": "0x01",
            "erase_memory": True
        },
        "post_program_steps": {
            "verify_checksum": True,
            "reset_ecu": True
        },
        "timeout": 300
    }
    
    # 2. 发送任务
    task_id = await create_task(device_id, task)
    
    # 3. 监控进度
    while True:
        status = await get_task_status(device_id, task_id)
        
        if status['status'] == 'success':
            return {"success": True, "task_id": task_id}
        elif status['status'] == 'failed':
            return {"success": False, "error": status['error_message']}
        
        # 进度回调
        if 'progress' in status:
            on_progress(status['progress'])
        
        await asyncio.sleep(1)
```

## 性能优化

### 1. 任务并发

```python
# 任务引擎配置
task_engine = TaskEngine(
    vehicle_comm=vehicle_comm,
    server_client=server_client,
    config={
        'max_concurrent_tasks': 5,  # 最大并发任务数
        'queue_max_size': 100,      # 任务队列大小
        'task_timeout': 10          # 默认超时
    }
)
```

### 2. 连接池

```python
# 复用CAN/DoIP连接
class ConnectionPool:
    def __init__(self, max_connections: int = 10):
        self.pool = {}
        self.max_connections = max_connections
    
    async def get_connection(self, ecu_id: str):
        if ecu_id not in self.pool:
            if len(self.pool) >= self.max_connections:
                # 清理最旧的连接
                oldest = next(iter(self.pool))
                await self.pool[oldest].close()
                del self.pool[oldest]
            
            # 创建新连接
            self.pool[ecu_id] = await create_connection(ecu_id)
        
        return self.pool[ecu_id]
```

### 3. 批量任务优化

```python
# 合并多个读取请求
async def batch_read_dids(device_id: str, dids: list):
    """批量读取多个DID"""
    
    tasks = [
        create_task(service_id="0x22", parameters=[hex(did)])
        for did in dids
    ]
    
    # 并发执行
    results = await asyncio.gather(*[
        execute_task(device_id, task) for task in tasks
    ])
    
    return {did: result['data']['value'] for did, result in zip(dids, results)}
```

## 监控与运维

### 1. 日志查看

```bash
# 实时查看诊断日志
tail -f /var/log/vehicle_diag_agent/vehicle_diag_agent.log

# 查看审计日志
tail -f /var/log/vehicle_diag_agent/audit/audit.log

# 查看错误日志
grep ERROR /var/log/vehicle_diag_agent/vehicle_diag_agent.log
```

### 2. 性能监控

```python
# 获取设备状态
status = requests.get('http://server/api/v1/devices/device_001/status').json()

print(f"在线状态: {status['online_status']}")
print(f"当前任务: {status['current_tasks']}")
print(f"CPU使用率: {status['hardware_status']['cpu_usage']}%")
print(f"内存使用率: {status['hardware_status']['memory_usage']}%")
print(f"CAN错误数: {status['communication_stats']['can_error_count']}")
```

### 3. 告警处理

```python
# 订阅告警事件
ws = new WebSocket('ws://server/api/v1/devices/device_001/alerts')

ws.onmessage = (event) => {
    alert = JSON.parse(event.data)
    
    if (alert.severity === 'critical') {
        // 发送短信/邮件通知
        sendNotification(alert)
    }
    
    // 记录告警
    logAlert(alert)
}
```

## 故障排查

### 问题1: 任务超时

**排查步骤:**
1. 检查CAN总线状态: `ip link show can0`
2. 检查ECU响应: `cansend can0 7E0#2201`
3. 查看日志: `grep TIMEOUT logs/*.log`
4. 增加超时时间

### 问题2: 安全访问失败

**排查步骤:**
1. 确认会话状态
2. 验证安全算法
3. 检查种子-密钥参数
4. 查看ECU日志

### 问题3: 连接断开

**排查步骤:**
1. 检查网络连接
2. 查看心跳日志
3. 检查服务器状态
4. 重启代理服务

## 安全建议

1. **启用TLS加密**: `tls_enabled: true`
2. **限制服务访问**: 配置允许的服务ID白名单
3. **速率限制**: 防止过度请求
4. **审计日志**: 记录所有操作
5. **访问控制**: 基于角色的权限管理

## 部署清单

- [ ] 安装Python 3.8+
- [ ] 配置SocketCAN接口
- [ ] 安装Python依赖
- [ ] 配置device.yaml
- [ ] 配置TLS证书(如需要)
- [ ] 启动诊断代理
- [ ] 验证连接状态
- [ ] 测试诊断功能
- [ ] 配置监控告警
- [ ] 编写运维文档
