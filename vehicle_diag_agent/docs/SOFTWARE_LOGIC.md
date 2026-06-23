# Linux端诊断代理 - 软件逻辑详解

## 一、整体架构设计

### 1.1 分层架构

```
┌─────────────────────────────────────────────────────────────┐
│                    应用层 (Application Layer)                │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    Main Entry (main.py)               │  │
│  │  - 应用初始化                                          │  │
│  │  - 生命周期管理                                        │  │
│  │  - 信号处理                                           │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    业务层 (Business Layer)                   │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │ 任务引擎   │  │ 状态管理器 │  │ 告警管理器 │           │
│  │TaskEngine  │  │StateManager│  │AlertManager│           │
│  └────────────┘  └────────────┘  └────────────┘           │
│                                                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │ 任务队列   │  │ 心跳管理器 │  │ 车辆通信器 │           │
│  │ TaskQueue  │  │HeartbeatMgr│  │VehicleComm │           │
│  └────────────┘  └────────────┘  └────────────┘           │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    通信层 (Communication Layer)              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │ 服务器客户端│  │ CAN连接    │  │ DoIP连接   │           │
│  │ServerClient│  │CANConnection│ │DoIPConnection│          │
│  └────────────┘  └────────────┘  └────────────┘           │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    基础层 (Infrastructure Layer)             │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │ 配置管理   │  │ 日志系统   │  │ 审计日志   │           │
│  │ConfigMgr   │  │  Logger    │  │AuditLogger │           │
│  └────────────┘  └────────────┘  └────────────┘           │
│                                                              │
│  ┌────────────┐  ┌────────────┐                            │
│  │ 数据模型   │  │ 硬件监控   │                            │
│  │  Models    │  │HwMonitor   │                            │
│  └────────────┘  └────────────┘                            │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 模块职责

| 模块 | 职责 | 关键功能 |
|------|------|---------|
| **Main** | 应用入口 | 初始化、生命周期管理、信号处理 |
| **TaskEngine** | 任务执行 | 任务调度、诊断执行、刷写执行 |
| **TaskQueue** | 任务队列 | 优先级队列、任务入队/出队 |
| **StateManager** | 状态管理 | 设备状态、硬件监控、状态上报 |
| **AlertManager** | 告警管理 | 告警检测、告警上报 |
| **HeartbeatManager** | 心跳管理 | 心跳发送、超时检测 |
| **VehicleCommunicator** | 车辆通信 | CAN/DoIP路由、连接管理 |
| **ServerClient** | 服务器通信 | 任务接收、结果上报、状态同步 |
| **CANConnection** | CAN通信 | UDS协议、ISO-TP、CAN帧收发 |
| **DoIPConnection** | DoIP通信 | DoIP协议、以太网通信 |

## 二、核心执行流程

### 2.1 应用启动流程

```
开始
  │
  ├─ 1. 加载配置文件
  │     ConfigManager.load('./config/device.yaml')
  │
  ├─ 2. 初始化日志系统
  │     Logger(name, level, log_dir)
  │     AuditLogger(log_dir)
  │
  ├─ 3. 连接Web服务器
  │     ServerClient.connect()
  │     ├─ 建立TCP连接
  │     ├─ TLS握手（如启用）
  │     └─ 设备认证
  │
  ├─ 4. 初始化车辆通信
  │     VehicleCommunicator.initialize()
  │     ├─ CAN连接初始化
  │     │   ├─ 打开CAN总线
  │     │   ├─ 建立ISO-TP连接
  │     │   └─ 创建UDS客户端
  │     │
  │     └─ DoIP连接初始化（如启用）
  │         ├─ 建立TCP连接
  │         └─ 创建DoIP客户端
  │
  ├─ 5. 初始化状态管理
  │     StateManager.start()
  │     ├─ 启动硬件监控线程
  │     └─ 启动状态上报线程
  │
  ├─ 6. 初始化任务引擎
  │     TaskEngine.start()
  │     └─ 启动任务处理循环
  │
  ├─ 7. 启动心跳管理
  │     HeartbeatManager.start()
  │     └─ 启动心跳发送线程
  │
  └─ 8. 进入主循环
        ├─ 监听服务器任务
        ├─ 处理信号中断
        └─ 等待退出
```

### 2.2 任务执行流程

```
任务接收
  │
  ├─ ServerClient.receive_task()
  │   └─ 接收JSON任务: {task_id, task_type, ...}
  │
  ├─ TaskEngine.submit_task(task)
  │   └─ TaskQueue.put(task, priority)
  │
  └─ TaskEngine._task_loop() [后台线程]
      │
      ├─ 从队列获取任务
      │   task = TaskQueue.get()
      │
      ├─ 执行任务
      │   ├─ if task_type == "diagnose":
      │   │     _execute_diagnose_task(task)
      │   │
      │   └─ if task_type == "flash":
      │         _execute_flash_task(task)
      │
      ├─ 返回结果
      │   ServerClient.report_result(task_id, result)
      │
      └─ 继续处理下一个任务
```

### 2.3 诊断任务执行流程

```
_execute_diagnose_task(task)
  │
  ├─ 1. 解析任务参数
  │     ├─ target_ecu: {name, can_id/ip_address}
  │     ├─ service_id: UDS服务ID
  │     ├─ parameters: 服务参数
  │     └─ timeout: 超时时间
  │
  ├─ 2. 选择通信方式
  │     ├─ if communication_type == "can":
  │     │     conn = VehicleCommunicator.get_can_connection()
  │     │
  │     └─ if communication_type == "ethernet":
  │           conn = VehicleCommunicator.get_doip_connection()
  │
  ├─ 3. 执行UDS服务
  │     │
  │     ├─ service_id == 0x10: 会话控制
  │     │     └─ CANConnection.change_session(session_type)
  │     │         └─ UDSClient.change_session(newsession)
  │     │
  │     ├─ service_id == 0x22: 读数据
  │     │     └─ CANConnection.read_data_by_identifier(did)
  │     │         └─ UDSClient.read_data_by_identifier(dids)
  │     │
  │     ├─ service_id == 0x2E: 写数据
  │     │     └─ CANConnection.write_data_by_identifier(did, data)
  │     │         └─ UDSClient.write_data_by_identifier(did, data)
  │     │
  │     ├─ service_id == 0x19: 读DTC
  │     │     └─ UDSClient.get_dtc_by_status_mask(mask)
  │     │
  │     ├─ service_id == 0x14: 清除DTC
  │     │     └─ UDSClient.clear_dtc(mask)
  │     │
  │     ├─ service_id == 0x27: 安全访问
  │     │     └─ CANConnection.security_access(level)
  │     │         ├─ 请求种子: UDSClient.request_seed(level)
  │     │         ├─ 计算密钥: security_algo(seed)
  │     │         └─ 发送密钥: UDSClient.send_key(level, key)
  │     │
  │     └─ service_id == 0x31: 例程控制
  │           └─ UDSClient.routine_control(routine_id, control_type)
  │
  ├─ 4. 处理响应
  │     ├─ if response.positive:
  │     │     返回 response.data
  │     │
  │     └─ if response.negative:
  │           抛出异常: NegativeResponseException(NRC)
  │
  └─ 5. 返回结果
        └─ TaskResult(status='success', data=result)
```

### 2.4 CAN通信流程

```
CAN帧发送流程:
  │
  ├─ UDSClient.read_data_by_identifier(0xF187)
  │   └─ 构造UDS请求: [0x22, 0xF1, 0x87]
  │
  ├─ PythonIsoTpConnection.send(request)
  │   └─ ISO-TP封装
  │       ├─ 单帧: [0x03, 0x22, 0xF1, 0x87, 0x00, 0x00, 0x00, 0x00]
  │       └─ 多帧: 首帧 + 流控 + 连续帧
  │
  ├─ isotp.NotifierBasedCanStack.send(can_frame)
  │   └─ 添加CAN ID: 0x7E0
  │
  └─ can.Bus.send(can_message)
      └─ 发送到CAN总线

CAN帧接收流程:
  │
  ├─ can.Bus.recv() [异步]
  │   └─ 接收CAN帧: ID=0x7E8, Data=[...]
  │
  ├─ isotp.NotifierBasedCanStack.recv()
  │   └─ ISO-TP解包
  │       ├─ 单帧: 提取数据
  │       └─ 多帧: 组装完整数据
  │
  ├─ PythonIsoTpConnection.recv()
  │   └─ 返回ISO-TP数据
  │
  └─ UDSClient处理响应
      ├─ 解析UDS响应: [0x62, 0xF1, 0x87, <VIN数据>]
      └─ 返回结果: "LSVAM2180E2123456"
```

## 三、核心类设计

### 3.1 VehicleDiagAgent (主类)

```python
class VehicleDiagAgent:
    """诊断代理主类 - 管理整个应用生命周期"""
    
    属性:
        config_manager: ConfigManager    # 配置管理器
        logger: Logger                   # 日志记录器
        server_client: ServerClient      # 服务器客户端
        vehicle_comm: VehicleCommunicator # 车辆通信器
        state_manager: StateManager      # 状态管理器
        task_engine: TaskEngine          # 任务引擎
        heartbeat_manager: HeartbeatManager # 心跳管理器
    
    方法:
        initialize() -> None
            """初始化所有模块"""
            
        start() -> None
            """启动所有模块"""
            
        stop() -> None
            """停止所有模块"""
            
        run() -> None
            """运行主循环"""
```

### 3.2 TaskEngine (任务引擎)

```python
class TaskEngine:
    """任务执行引擎 - 管理诊断和刷写任务"""
    
    属性:
        task_queue: TaskQueue            # 任务队列
        vehicle_comm: VehicleCommunicator # 车辆通信器
        server_client: ServerClient      # 服务器客户端
        max_concurrent_tasks: int        # 最大并发任务数
        _active_tasks: Dict[str, Task]   # 活动任务字典
    
    方法:
        start() -> None
            """启动任务处理循环"""
            
        stop() -> None
            """停止任务引擎"""
            
        submit_task(task: dict) -> bool
            """提交任务到队列"""
            
        _task_loop() -> None [后台线程]
            """任务处理主循环"""
            
        _execute_task(task: dict) -> None
            """执行单个任务"""
            
        _execute_diagnose_task(task: dict) -> Any
            """执行诊断任务"""
            
        _execute_flash_task(task: dict) -> Any
            """执行刷写任务"""
```

### 3.3 CANConnection (CAN连接)

```python
class CANConnection:
    """CAN总线连接 - 封装python-can和udsoncan"""
    
    属性:
        interface: str                   # CAN接口名
        request_id: int                  # 请求CAN ID
        response_id: int                 # 响应CAN ID
        _bus: can.Bus                    # CAN总线实例
        _stack: isotp.CanStack           # ISO-TP协议栈
        _conn: PythonIsoTpConnection     # ISO-TP连接
        _client: udsoncan.Client         # UDS客户端
    
    方法:
        open_bus() -> None
            """打开CAN总线"""
            
        connect() -> None
            """建立ISO-TP连接"""
            
        get_client() -> Client
            """获取UDS客户端"""
            
        change_session(session_type: int) -> bool
            """切换诊断会话"""
            
        read_data_by_identifier(did: int) -> bytes
            """读取数据标识符"""
            
        write_data_by_identifier(did: int, data: bytes) -> bool
            """写入数据标识符"""
            
        security_access(level: int) -> bool
            """安全访问"""
            
        close() -> None
            """关闭连接"""
```

### 3.4 StateManager (状态管理器)

```python
class StateManager:
    """状态管理器 - 管理设备和任务状态"""
    
    属性:
        server_client: ServerClient      # 服务器客户端
        vehicle_comm: VehicleCommunicator # 车辆通信器
        hardware_monitor: HardwareMonitor # 硬件监控器
        _state: Dict[str, Any]           # 当前状态
        _is_running: bool                # 运行标志
    
    方法:
        start() -> None
            """启动状态管理"""
            
        stop() -> None
            """停止状态管理"""
            
        update_state(key: str, value: Any) -> None
            """更新状态"""
            
        get_state(key: str) -> Any
            """获取状态"""
            
        _hardware_monitor_loop() -> None [后台线程]
            """硬件监控循环"""
            
        _state_report_loop() -> None [后台线程]
            """状态上报循环"""
```

## 四、状态机设计

### 4.1 应用状态机

```
        ┌─────────┐
        │  IDLE   │ (空闲)
        └────┬────┘
             │ initialize()
             ▼
        ┌─────────┐
        │  INIT   │ (初始化)
        └────┬────┘
             │ start()
             ▼
        ┌─────────┐
        │ RUNNING │ (运行中) ◄──────┐
        └────┬────┘                 │
             │                      │
             │ 正常运行              │
             └──────────────────────┘
             │
             │ stop() / error
             ▼
        ┌─────────┐
        │ STOPPED │ (已停止)
        └─────────┘
```

### 4.2 任务状态机

```
        ┌─────────┐
        │ PENDING │ (待执行)
        └────┬────┘
             │ dequeue()
             ▼
        ┌─────────┐
        │ RUNNING │ (执行中)
        └────┬────┘
             │
             ├─ success ──► ┌─────────┐
             │              │ SUCCESS │ (成功)
             │              └─────────┘
             │
             ├─ timeout ──► ┌─────────┐
             │              │ TIMEOUT │ (超时)
             │              └─────────┘
             │
             ├─ error ────► ┌─────────┐
             │              │ FAILED  │ (失败)
             │              └─────────┘
             │
             └─ cancel ───► ┌─────────┐
                            │CANCELLED│ (已取消)
                            └─────────┘
```

### 4.3 连接状态机

```
        ┌──────────┐
        │DISCONNECTED│ (未连接)
        └─────┬─────┘
              │ connect()
              ▼
        ┌──────────┐
        │ CONNECTING│ (连接中)
        └─────┬─────┘
              │
              ├─ success ──► ┌──────────┐
              │              │CONNECTED │ (已连接) ◄──┐
              │              └──────────┘             │
              │                                        │
              │              正常通信                   │
              │              └─────────────────────────┘
              │
              ├─ timeout ──► ┌──────────┐
              │              │  TIMEOUT │ (超时)
              │              └─────┬────┘
              │                    │ reconnect()
              │                    └──────────┐
              │                               │
              └─ error ────► ┌──────────┐     │
                             │  ERROR   │ ────┘
                             └──────────┘
```

## 五、并发模型

### 5.1 线程/协程架构

```
主线程 (Main Thread)
  │
  ├─ 主事件循环 (asyncio)
  │   ├─ 任务接收协程
  │   ├─ 任务执行协程
  │   └─ 信号处理协程
  │
  └─ 后台线程池
      ├─ 硬件监控线程
      ├─ 状态上报线程
      ├─ 心跳发送线程
      └─ CAN接收线程 (Notifier)
```

### 5.2 任务并发控制

```python
# 任务引擎并发模型
async def _task_loop(self):
    """任务处理主循环"""
    
    while self._is_running:
        # 等待队列中有任务
        task = await self.task_queue.get()
        
        # 检查并发限制
        while len(self._active_tasks) >= self.max_concurrent_tasks:
            # 等待有任务完成
            await asyncio.sleep(0.1)
        
        # 创建任务协程
        task_coro = self._execute_task(task)
        
        # 启动任务（不等待完成）
        task_id = task['task_id']
        self._active_tasks[task_id] = asyncio.create_task(task_coro)
        
        # 设置完成回调
        self._active_tasks[task_id].add_done_callback(
            lambda _: self._active_tasks.pop(task_id, None)
        )
```

### 5.3 CAN通信并发

```python
# CAN Notifier模式
class CANConnection:
    def open_bus(self):
        # 创建CAN总线
        self._bus = can.Bus(interface='socketcan', channel='can0')
        
        # 创建Notifier（后台线程）
        self._notifier = can.Notifier(self._bus, [])
        
    def connect(self):
        # 创建ISO-TP协议栈（使用Notifier）
        self._stack = isotp.NotifierBasedCanStack(
            bus=self._bus,
            notifier=self._notifier,
            address=isotp.Address(...)
        )
        
        # 启动协议栈（后台线程处理CAN帧）
        self._stack.start()
```

## 六、错误处理机制

### 6.1 错误处理层次

```
┌─────────────────────────────────────────┐
│  应用层错误处理                          │
│  - 未捕获异常 -> 记录日志并优雅退出       │
│  - 信号中断 -> 停止所有模块              │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│  任务层错误处理                          │
│  - 任务超时 -> 返回TIMEOUT状态           │
│  - 任务失败 -> 返回FAILED状态+错误信息    │
│  - 负响应 -> 解析NRC并抛出异常           │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│  通信层错误处理                          │
│  - 连接失败 -> 重连机制                  │
│  - 发送失败 -> 重试机制                  │
│  - 接收超时 -> 超时重试                  │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│  底层错误处理                            │
│  - CAN错误 -> 计数并告警                 │
│  - ISO-TP错误 -> 重传                    │
│  - UDS错误 -> 返回NRC                    │
└─────────────────────────────────────────┘
```

### 6.2 重试机制

```python
async def execute_with_retry(func, max_retries=3, delay=1.0):
    """带重试的执行"""
    
    for attempt in range(max_retries):
        try:
            result = await func()
            return result
            
        except TimeoutError:
            if attempt < max_retries - 1:
                logger.warn(f"超时，重试 {attempt + 1}/{max_retries}")
                await asyncio.sleep(delay * (attempt + 1))
            else:
                raise
                
        except NegativeResponseException as e:
            # NRC错误不重试
            raise
            
        except Exception as e:
            if attempt < max_retries - 1:
                logger.error(f"执行失败: {e}，重试 {attempt + 1}/{max_retries}")
                await asyncio.sleep(delay)
            else:
                raise
```

### 6.3 超时控制

```python
async def execute_with_timeout(coro, timeout):
    """带超时的执行"""
    
    try:
        result = await asyncio.wait_for(coro, timeout=timeout)
        return result
        
    except asyncio.TimeoutError:
        logger.error(f"执行超时: {timeout}秒")
        raise TimeoutError(f"Task timeout after {timeout}s")
```

## 七、数据流图

### 7.1 诊断任务数据流

```
Web服务器
    │
    │ JSON任务
    │ {task_type: "diagnose",
    │  service_id: "0x22",
    │  parameters: ["0xF187"]}
    ▼
ServerClient
    │
    │ 解析JSON
    │ task_data: dict
    ▼
TaskEngine
    │
    │ 入队
    ▼
TaskQueue
    │
    │ 出队
    ▼
TaskEngine._execute_diagnose_task()
    │
    │ 选择连接
    ▼
VehicleCommunicator
    │
    │ 获取CAN连接
    ▼
CANConnection
    │
    │ 调用UDS服务
    ▼
UDSClient.read_data_by_identifier(0xF187)
    │
    │ 构造请求
    │ request: [0x22, 0xF1, 0x87]
    ▼
PythonIsoTpConnection
    │
    │ ISO-TP封装
    │ isotp_frame: [0x03, 0x22, 0xF1, 0x87, ...]
    ▼
isotp.CanStack
    │
    │ 添加CAN ID
    │ can_id: 0x7E0
    ▼
can.Bus
    │
    │ 发送到CAN总线
    ▼
═══════════════════════════════════
    CAN总线 (物理层)
═══════════════════════════════════
    │
    │ ECU响应
    │ can_id: 0x7E8
    │ data: [0x62, 0xF1, 0x87, <VIN>]
    ▼
can.Bus.recv()
    │
    │ 接收CAN帧
    ▼
isotp.CanStack
    │
    │ ISO-TP解包
    │ response: [0x62, 0xF1, 0x87, <VIN>]
    ▼
UDSClient
    │
    │ 解析UDS响应
    │ result: "LSVAM2180E2123456"
    ▼
TaskEngine
    │
    │ 构造结果
    │ TaskResult(status='success', data=result)
    ▼
ServerClient.report_result()
    │
    │ JSON结果
    │ {status: "success",
    │  data: {vin: "LSVAM2180E2123456"}}
    ▼
Web服务器
```

### 7.2 状态更新数据流

```
HardwareMonitor [后台线程]
    │
    │ 定时采集 (每10秒)
    │ ├─ CPU使用率
    │ ├─ 内存使用率
    │ ├─ 磁盘使用率
    │ └─ CAN错误计数
    ▼
StateManager
    │
    │ 更新状态
    │ _state['hardware'] = {...}
    ▼
AlertManager
    │
    │ 检查告警
    │ if cpu_usage > threshold:
    │     alert = Alert(...)
    ▼
ServerClient.report_alert()
    │
    │ 上报告警
    ▼
Web服务器
```

## 八、配置管理

### 8.1 配置层次

```yaml
# device.yaml 结构
server:              # 服务器配置
  url: string
  port: int
  device_id: string
  tls_enabled: bool

can:                 # CAN配置
  interface: string
  channel: string
  bitrate: int
  request_id: int
  response_id: int

doip:                # DoIP配置
  enabled: bool
  ip_address: string
  port: int

logging:             # 日志配置
  level: string
  log_dir: string

task:                # 任务配置
  max_concurrent_tasks: int
  task_timeout: int
  queue_max_size: int

alert:               # 告警配置
  cpu_threshold: int
  memory_threshold: int
```

### 8.2 配置加载流程

```python
class ConfigManager:
    def load(self) -> dict:
        """加载配置"""
        
        # 1. 读取YAML文件
        with open(self.config_file) as f:
            config = yaml.safe_load(f)
        
        # 2. 环境变量覆盖
        config = self._apply_env_vars(config)
        
        # 3. 验证配置
        self._validate(config)
        
        return config
```

## 九、日志系统

### 9.1 日志层次

```
Logger (应用日志)
  ├─ INFO: 正常操作
  │   - 任务开始/完成
  │   - 连接建立/断开
  │   - 状态更新
  │
  ├─ WARN: 警告信息
  │   - 重试操作
  │   - 超时重连
  │   - 资源告警
  │
  ├─ ERROR: 错误信息
  │   - 任务失败
  │   - 通信错误
  │   - 异常情况
  │
  └─ DEBUG: 调试信息
      - CAN帧详情
      - UDS请求/响应
      - 内部状态

AuditLogger (审计日志)
  ├─ 任务审计
  │   - 任务创建
  │   - 任务执行
  │   - 任务结果
  │
  ├─ 通信审计
  │   - 发送数据
  │   - 接收数据
  │
  └─ 安全审计
      - 安全访问
      - 认证操作
      - 权限变更
```

### 9.2 日志格式

```
应用日志:
2024-01-17 10:30:00,123 - vehicle_diag_agent - INFO - Task task-001 started
2024-01-17 10:30:00,456 - vehicle_diag_agent - INFO - CAN frame sent: ID=0x7E0, Data=[22 F1 87]
2024-01-17 10:30:00,789 - vehicle_diag_agent - INFO - Task task-001 completed, time=125ms

审计日志:
2024-01-17 10:30:00 | TASK | task-001 | start | {"service_id": "0x22", "parameters": ["0xF187"]}
2024-01-17 10:30:00 | COMM | send | CAN | {"can_id": "0x7E0", "data": "22F187"}
2024-01-17 10:30:00 | TASK | task-001 | complete | {"status": "success", "time": 125}
```

## 十、性能优化

### 10.1 关键优化点

1. **连接复用**: CAN/DoIP连接保持打开，避免重复建立
2. **异步I/O**: 使用asyncio实现非阻塞操作
3. **任务并发**: 多任务并行执行
4. **队列优先级**: 高优先级任务优先处理
5. **批量操作**: 合并多个小请求

### 10.2 资源管理

```python
# 连接池
class ConnectionPool:
    _connections: Dict[str, Connection] = {}
    _max_connections: int = 10
    
    async def get(self, ecu_id: str) -> Connection:
        if ecu_id not in self._connections:
            if len(self._connections) >= self._max_connections:
                # 清理最久未使用的连接
                self._cleanup()
            self._connections[ecu_id] = await self._create(ecu_id)
        return self._connections[ecu_id]

# 内存管理
class TaskQueue:
    max_size: int = 100  # 限制队列大小
    
    async def put(self, task):
        if self.size() >= self.max_size:
            raise QueueFullError()
        # 入队...
```

## 总结

Linux端诊断代理的软件逻辑特点：

✅ **分层架构**: 清晰的职责划分
✅ **异步并发**: 高效的任务处理
✅ **状态管理**: 完整的状态机设计
✅ **错误处理**: 多层次的容错机制
✅ **可扩展性**: 模块化设计易于扩展
✅ **可维护性**: 完善的日志和监控

核心设计思想：
- **单一职责**: 每个模块专注一个功能
- **依赖注入**: 模块间通过接口交互
- **事件驱动**: 异步事件处理模型
- **配置驱动**: 行为可通过配置调整
