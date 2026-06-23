# 状态机实现详解

## 状态机在代码中的位置

本项目采用**隐式状态机**设计，通过布尔标志和枚举状态来实现状态管理，而非显式的状态机框架。

## 一、应用状态机

### 实现位置: `main.py`

**文件**: `vehicle_diag_agent/main.py`

**类**: `VehicleDiagAgent`

```python
class VehicleDiagAgent:
    """车辆诊断代理主类"""
    
    def __init__(self, config_file: str = './config/device.yaml'):
        # ...
        self._is_running = False  # 应用状态标志
    
    async def initialize(self) -> None:
        """初始化状态: IDLE → INIT"""
        # 加载配置
        # 初始化日志
        # 连接服务器
        # 初始化车辆通信
        # ...
    
    async def start(self) -> None:
        """启动状态: INIT → RUNNING"""
        if self._is_running:  # 检查当前状态
            return
        
        self._is_running = True  # 状态转换
        
        # 启动所有模块
        await self.heartbeat_manager.start()
        await self.state_manager.start()
        await self.task_engine.start()
        
        # 进入主循环
        await self._task_receive_loop()
    
    async def stop(self) -> None:
        """停止状态: RUNNING → STOPPED"""
        if not self._is_running:  # 检查当前状态
            return
        
        self._is_running = False  # 状态转换
        
        # 停止所有模块
        if self.task_engine:
            await self.task_engine.stop()
        if self.state_manager:
            await self.state_manager.stop()
        # ...
    
    async def run(self) -> None:
        """运行主循环"""
        try:
            await self.initialize()  # IDLE → INIT
            await self.start()       # INIT → RUNNING
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.exception(f"Fatal error: {e}")
        finally:
            await self.stop()        # RUNNING → STOPPED
```

**状态转换图**:
```
__init__() → IDLE (空闲)
     ↓ initialize()
   INIT (初始化)
     ↓ start()
   RUNNING (运行中) ←──┐
     │                  │
     │ 正常运行          │
     └──────────────────┘
     ↓ stop()
   STOPPED (已停止)
```

## 二、任务状态机

### 2.1 状态定义

**文件**: `src/models/task_models.py`

**类**: `TaskStatus` (枚举)

```python
class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 待执行
    RUNNING = "running"      # 执行中
    SUCCESS = "success"      # 成功
    FAILED = "failed"        # 失败
    TIMEOUT = "timeout"      # 超时
    CANCELLED = "cancelled"  # 已取消
```

### 2.2 状态转换实现

**文件**: `src/task/task_engine.py`

**类**: `TaskEngine`

**方法**: `_execute_task()`

```python
async def _execute_task(self, task_data: Dict[str, Any]) -> None:
    """执行任务 - 状态转换逻辑"""
    
    task_id = task_data.get('task_id')
    
    # 状态转换: PENDING → RUNNING
    if self.state_manager:
        self.state_manager.update_task_status(task_id, 'running')
    
    start_time = time.time()
    
    try:
        # 执行任务
        if task_type == TaskType.DIAGNOSE.value:
            result = await self._execute_diagnose_task(task_data)
        elif task_type == TaskType.FLASH.value:
            result = await self._execute_flash_task(task_data)
        
        # 状态转换: RUNNING → SUCCESS
        task_result = TaskResult(
            task_id=task_id,
            status=TaskStatus.SUCCESS,  # 设置成功状态
            data=result,
            execution_time=execution_time
        )
        
        if self.state_manager:
            self.state_manager.update_task_status(task_id, 'success')
    
    except asyncio.TimeoutError:
        # 状态转换: RUNNING → TIMEOUT
        task_result = TaskResult(
            task_id=task_id,
            status=TaskStatus.TIMEOUT,  # 设置超时状态
            error_code='TIMEOUT',
            error_message='Task execution timeout',
            execution_time=execution_time
        )
        
        if self.state_manager:
            self.state_manager.update_task_status(task_id, 'timeout')
    
    except Exception as e:
        # 状态转换: RUNNING → FAILED
        task_result = TaskResult(
            task_id=task_id,
            status=TaskStatus.FAILED,  # 设置失败状态
            error_code='FAILED',
            error_message=str(e),
            execution_time=execution_time
        )
        
        if self.state_manager:
            self.state_manager.update_task_status(task_id, 'failed')
```

**状态转换图**:
```
创建任务
    ↓
PENDING (待执行)
    ↓ 出队执行
RUNNING (执行中)
    ├─ 成功 ──→ SUCCESS
    ├─ 超时 ──→ TIMEOUT
    ├─ 异常 ──→ FAILED
    └─ 取消 ──→ CANCELLED
```

### 2.3 状态存储

**文件**: `src/state/state_manager.py`

**类**: `StateManager`

```python
class StateManager:
    """状态管理器"""
    
    def __init__(self, ...):
        # ...
        self._task_status: Dict[str, str] = {}  # 任务状态字典
    
    def update_task_status(self, task_id: str, status: str) -> None:
        """更新任务状态"""
        self._task_status[task_id] = status
    
    def get_task_status(self, task_id: str) -> Optional[str]:
        """获取任务状态"""
        return self._task_status.get(task_id)
```

## 三、设备状态机

### 3.1 状态定义

**文件**: `src/models/state_models.py`

**类**: `OnlineStatus` (枚举)

```python
class OnlineStatus(str, Enum):
    """在线状态枚举"""
    ONLINE = "online"      # 在线
    OFFLINE = "offline"    # 离线
    BUSY = "busy"          # 忙碌
```

**类**: `InterfaceStatus` (枚举)

```python
class InterfaceStatus(str, Enum):
    """接口状态枚举"""
    OK = "ok"                  # 正常
    ERROR = "error"            # 错误
    UNAVAILABLE = "unavailable"  # 不可用
```

### 3.2 状态更新实现

**文件**: `src/state/state_manager.py`

**类**: `StateManager`

```python
async def _monitor_loop(self) -> None:
    """监控循环 - 定期更新状态"""
    while self._is_running:
        try:
            # 检查硬件状态
            await self._check_hardware_status()
            
            # 上报设备状态
            await self._report_device_status()
            
            await asyncio.sleep(self.report_interval)
            
        except asyncio.CancelledError:
            break

async def _check_hardware_status(self) -> None:
    """检查硬件状态并触发告警"""
    # 检查CPU
    cpu_usage = HardwareMonitor.get_cpu_usage()
    if cpu_usage > self._cpu_threshold:
        # 状态转换: ONLINE → BUSY
        await self.alert_manager.report_resource_warning(
            resource_type='cpu',
            current_value=cpu_usage,
            threshold=self._cpu_threshold
        )
    
    # 检查内存
    memory_usage = HardwareMonitor.get_memory_usage()
    if memory_usage > self._memory_threshold:
        # 状态转换: ONLINE → BUSY
        await self.alert_manager.report_resource_warning(
            resource_type='memory',
            current_value=memory_usage,
            threshold=self._memory_threshold
        )

async def _report_device_status(self) -> None:
    """上报设备状态"""
    # 构建状态对象
    device_status = DeviceStatus(
        device_id=self.server_client.device_id,
        online_status=OnlineStatus.ONLINE,  # 设置在线状态
        current_tasks=self._current_tasks,
        hardware_status=HardwareStatus(
            can_interface=InterfaceStatus.OK,  # CAN接口状态
            ethernet_interface=InterfaceStatus.OK,  # 以太网接口状态
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            disk_usage=disk_usage
        ),
        communication_stats=self._communication_stats,
        uptime=int(time.time() - self._start_time)
    )
    
    # 发送到服务器
    await self.server_client.report_status(device_status.dict())
```

**状态转换图**:
```
启动
    ↓
ONLINE (在线)
    ├─ 资源超限 ──→ BUSY (忙碌)
    │                  ↓
    │              资源恢复
    │                  ↓
    └──────────────────┘
    ↓ 断开连接
OFFLINE (离线)
```

## 四、连接状态机

### 4.1 连接状态标志

**文件**: `src/communication/server_client.py`

**类**: `ServerClient`

```python
class ServerClient:
    """服务器客户端"""
    
    def __init__(self, config: Dict[str, Any]):
        # ...
        self._is_connected = False  # 连接状态标志
    
    async def connect(self) -> bool:
        """连接服务器"""
        try:
            # 建立TCP/TLS连接
            self._reader, self._writer = await asyncio.open_connection(
                self.url, self.port
            )
            
            # 状态转换: DISCONNECTED → CONNECTED
            self._is_connected = True
            return True
            
        except Exception as e:
            # 状态保持: DISCONNECTED
            self._is_connected = False
            raise ConnectionError(f"Failed to connect: {e}")
    
    async def disconnect(self) -> None:
        """断开连接"""
        if self._writer:
            self._writer.close()
            await self._writer.wait_closed()
        
        # 状态转换: CONNECTED → DISCONNECTED
        self._is_connected = False
    
    async def reconnect(self) -> bool:
        """重连"""
        # 状态转换: CONNECTED → DISCONNECTED
        await self.disconnect()
        
        # 状态转换: DISCONNECTED → CONNECTED
        return await self.connect()
```

**状态转换图**:
```
__init__() → DISCONNECTED (未连接)
    ↓ connect()
CONNECTING (连接中)
    ├─ 成功 ──→ CONNECTED (已连接) ←──┐
    │                                  │
    │                              保持连接
    │                                  │
    └──────────────────────────────────┘
    ↓ disconnect()
DISCONNECTED (未连接)
```

### 4.2 心跳状态管理

**文件**: `src/communication/heartbeat_manager.py`

**类**: `HeartbeatManager`

```python
class HeartbeatManager:
    """心跳管理器"""
    
    def __init__(self, ...):
        # ...
        self._is_running = False
        self._timeout_count = 0  # 超时计数
    
    async def start(self) -> None:
        """启动心跳"""
        if self._is_running:
            return
        
        self._is_running = True
        self._task = asyncio.create_task(self._heartbeat_loop())
    
    async def _heartbeat_loop(self) -> None:
        """心跳循环"""
        while self._is_running:
            try:
                # 发送心跳
                success = await self.server_client.send_heartbeat()
                
                if success:
                    # 状态保持: CONNECTED
                    self._timeout_count = 0
                else:
                    # 状态转换: CONNECTED → TIMEOUT
                    self._timeout_count += 1
                    
                    if self._timeout_count >= self._timeout_count_max:
                        # 触发超时回调
                        if self._on_timeout_callback:
                            await self._on_timeout_callback()
                
                await asyncio.sleep(self.interval)
                
            except asyncio.CancelledError:
                break
```

## 五、CAN连接状态机

### 实现位置: `src/vehicle/can_connection.py`

**类**: `CANConnection`

```python
class CANConnection:
    """CAN连接"""
    
    def __init__(self, ...):
        # ...
        self._is_open = False  # 连接状态标志
        self._error_count = 0  # 错误计数
    
    def open_bus(self) -> None:
        """打开CAN总线"""
        # 状态转换: CLOSED → OPEN
        self._bus = can.Bus(interface='socketcan', channel=self.interface)
        self._is_open = True
    
    def connect(self) -> None:
        """建立ISO-TP连接"""
        if self._conn or self._stack:
            self.disconnect()
        
        # 创建ISO-TP协议栈
        self._stack = isotp.NotifierBasedCanStack(
            bus=self._bus,
            notifier=self._notifier,
            address=address
        )
        self._conn = PythonIsoTpConnection(self._stack)
    
    async def close(self) -> None:
        """关闭连接"""
        # 状态转换: OPEN → CLOSED
        self.disconnect()
        
        if self._notifier:
            self._notifier.stop()
        
        if self._bus:
            self._bus.shutdown()
        
        self._is_open = False
```

**状态转换图**:
```
__init__() → CLOSED (关闭)
    ↓ open_bus()
OPENED (已打开)
    ↓ connect()
CONNECTED (已连接)
    ├─ 正常通信 ──→ CONNECTED
    ├─ 错误计数 ──→ ERROR
    │                  ↓
    │              重连
    │                  ↓
    └──────────────────┘
    ↓ close()
CLOSED (关闭)
```

## 六、状态机实现总结

### 实现方式对比

| 状态机类型 | 实现方式 | 文件位置 | 核心类 |
|-----------|---------|---------|--------|
| **应用状态** | 布尔标志 `_is_running` | `main.py` | `VehicleDiagAgent` |
| **任务状态** | 枚举 `TaskStatus` | `src/models/task_models.py` | `TaskStatus` |
| **设备状态** | 枚举 `OnlineStatus` | `src/models/state_models.py` | `OnlineStatus` |
| **连接状态** | 布尔标志 `_is_connected` | `src/communication/server_client.py` | `ServerClient` |
| **CAN状态** | 布尔标志 `_is_open` | `src/vehicle/can_connection.py` | `CANConnection` |

### 设计特点

#### 1. 隐式状态机
- **优点**: 简单直观，易于理解和维护
- **缺点**: 状态转换逻辑分散，难以全局把控
- **适用**: 状态较少、转换简单的场景

#### 2. 状态存储方式

```python
# 方式1: 布尔标志
self._is_running = False  # 二值状态

# 方式2: 枚举值
status = TaskStatus.RUNNING  # 多值状态

# 方式3: 字典存储
self._task_status[task_id] = 'running'  # 多实例状态
```

#### 3. 状态转换触发

```python
# 方式1: 方法调用触发
async def start(self):
    self._is_running = True  # 状态转换

# 方式2: 异常触发
try:
    result = await execute()
    status = TaskStatus.SUCCESS
except TimeoutError:
    status = TaskStatus.TIMEOUT  # 异常触发状态转换

# 方式3: 条件判断触发
if cpu_usage > threshold:
    status = OnlineStatus.BUSY  # 条件触发状态转换
```

### 状态转换规则

#### 应用状态
```python
IDLE → INIT      # initialize()
INIT → RUNNING   # start()
RUNNING → STOPPED # stop()
```

#### 任务状态
```python
PENDING → RUNNING   # 出队执行
RUNNING → SUCCESS   # 执行成功
RUNNING → FAILED    # 执行异常
RUNNING → TIMEOUT   # 执行超时
RUNNING → CANCELLED # 任务取消
```

#### 设备状态
```python
OFFLINE → ONLINE   # 连接成功
ONLINE → BUSY      # 资源超限
BUSY → ONLINE      # 资源恢复
ONLINE → OFFLINE   # 断开连接
```

#### 连接状态
```python
DISCONNECTED → CONNECTED  # connect()
CONNECTED → DISCONNECTED  # disconnect()
CONNECTED → TIMEOUT       # 心跳超时
TIMEOUT → CONNECTED       # 重连成功
```

### 状态查询接口

```python
# 应用状态
agent._is_running  # True/False

# 任务状态
state_manager.get_task_status(task_id)  # 'running'/'success'/...

# 设备状态
device_status.online_status  # OnlineStatus.ONLINE

# 连接状态
server_client._is_connected  # True/False
```

### 状态持久化

```python
# 状态上报到服务器
async def _report_device_status(self):
    device_status = DeviceStatus(
        online_status=OnlineStatus.ONLINE,
        hardware_status=hardware_status,
        # ...
    )
    await self.server_client.report_status(device_status.dict())
```

## 七、扩展建议

### 如需显式状态机框架

可使用Python状态机库:

```python
# 安装: pip install transitions

from transitions import Machine

class Task(object):
    states = ['pending', 'running', 'success', 'failed', 'timeout']
    
    def __init__(self):
        self.machine = Machine(
            model=self,
            states=Task.states,
            initial='pending',
            transitions=[
                {'trigger': 'start', 'source': 'pending', 'dest': 'running'},
                {'trigger': 'succeed', 'source': 'running', 'dest': 'success'},
                {'trigger': 'fail', 'source': 'running', 'dest': 'failed'},
                {'trigger': 'timeout', 'source': 'running', 'dest': 'timeout'},
            ]
        )

# 使用
task = Task()
task.start()     # pending → running
task.succeed()   # running → success
```

### 当前实现的优势

1. **轻量级**: 无需额外依赖
2. **直观**: 状态逻辑清晰可见
3. **灵活**: 易于添加新状态
4. **性能好**: 无状态机框架开销

## 总结

状态机在代码中的实现:

✅ **应用状态**: `main.py:VehicleDiagAgent._is_running`
✅ **任务状态**: `src/models/task_models.py:TaskStatus` + `src/task/task_engine.py`
✅ **设备状态**: `src/models/state_models.py:OnlineStatus` + `src/state/state_manager.py`
✅ **连接状态**: `src/communication/server_client.py:ServerClient._is_connected`
✅ **CAN状态**: `src/vehicle/can_connection.py:CANConnection._is_open`

采用隐式状态机设计，通过布尔标志和枚举实现，简洁高效。
