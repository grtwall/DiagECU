# **1. 实现模型**

## **1.1 上下文视图**

本组件作为车辆远程诊断系统的Linux端代理，部署在车载诊断设备（Linux开发板）上，充当服务器与车辆ECU之间的桥梁。

**部署环境**：
- 操作系统：Linux（建议Ubuntu 20.04或更高版本）
- 硬件接口：SocketCAN接口、车载以太网接口
- 运行时：Python 3.9+
- 通信方式：与服务器通过TCP/TLS通信，与车辆通过CAN/以太网通信

**上下文关系**：
```
┌─────────────────────────────────────────────────────────────┐
│                      Web服务器                                │
│                   (任务调度、数据存储)                         │
└────────────────────────┬────────────────────────────────────┘
                         │ TCP/TLS
                         │ JSON-RPC
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                  Linux诊断代理 (本组件)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 服务器通信模块 │  │  任务执行引擎  │  │ 车辆通信模块  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  协议处理模块  │  │  状态管理模块  │  │  日志审计模块  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │ CAN / Ethernet
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                      车辆ECU                                  │
│              (发动机、变速箱、车身控制等)                       │
└─────────────────────────────────────────────────────────────┘
```

## **1.2 服务/组件总体架构**

### **1.2.1 模块划分**

本组件采用模块化设计，分为以下核心模块：

**1. 服务器通信模块（Server Communication Module）**
- 职责：管理与Web服务器的连接、指令接收、结果上报
- 核心类：`ServerClient`、`HeartbeatManager`
- 依赖：`asyncio`、`ssl`、`json`

**2. 任务执行引擎（Task Execution Engine）**
- 职责：诊断任务和刷写任务的调度与执行
- 核心类：`TaskEngine`、`TaskQueue`、`DiagnoseTask`、`FlashTask`
- 依赖：服务器通信模块、车辆通信模块

**3. 车辆通信模块（Vehicle Communication Module）**
- 职责：CAN和以太网接口管理、与ECU通信
- 核心类：`VehicleCommunicator`、`CANConnection`、`DoIPConnection`
- 依赖：`python-can`、`udsoncan`、`doipclient`

**4. 状态管理模块（State Management Module）**
- 职责：设备状态监控、硬件状态采集、告警上报
- 核心类：`StateManager`、`HardwareMonitor`、`AlertManager`
- 依赖：`psutil`、服务器通信模块

**5. 日志审计模块（Logging & Audit Module）**
- 职责：运行日志记录、审计日志生成、日志上传
- 核心类：`Logger`、`AuditLogger`
- 依赖：`logging`、服务器通信模块

**6. 配置管理模块（Configuration Module）**
- 职责：设备配置加载、动态配置更新
- 核心类：`ConfigManager`
- 依赖：`yaml`、`json`

**说明**：使用成熟的第三方库处理协议，无需自己实现：
- **UDS协议**：使用`udsoncan`库，支持ISO 14229标准诊断服务
- **DoIP协议**：使用`doipclient`库，支持ISO 13400车载以太网诊断
- **CAN通信**：使用`python-can`库，支持SocketCAN接口

### **1.2.2 模块依赖关系**

```
┌─────────────────────────────────────────────────────────────┐
│                       主程序入口                              │
│                        main.py                               │
└──────────┬──────────────────────────────────┬───────────────┘
           │                                  │
           ↓                                  ↓
┌──────────────────────┐          ┌──────────────────────┐
│   配置管理模块         │          │   日志审计模块         │
│   ConfigManager      │          │   Logger/Audit       │
└──────────────────────┘          └──────────────────────┘
           │                                  │
           ↓                                  ↓
┌──────────────────────┐          ┌──────────────────────┐
│   服务器通信模块       │←─────────│   状态管理模块         │
│   ServerClient       │          │   StateManager       │
└──────────┬───────────┘          └──────────┬───────────┘
           │                                  │
           ↓                                  │
┌──────────────────────┐                     │
│   任务执行引擎         │←────────────────────┘
│   TaskEngine         │
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│   车辆通信模块         │
│   VehicleComm        │
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│   协议处理模块         │
│   ProtocolHandler    │
└──────────────────────┘
```

### **1.2.3 技术选型**

| 技术领域 | 选型方案 | 版本要求 | 选型理由 |
|---------|---------|---------|---------|
| 编程语言 | Python | 3.8.10 | 快速开发、丰富的硬件库、良好的异步支持 |
| 异步框架 | asyncio | 内置 | 高并发处理、非阻塞IO |
| CAN通信 | python-can | 4.6.1 | 标准的CAN接口库，支持SocketCAN |
| UDS协议 | udsoncan | 1.26.0 | 成熟的UDS协议库，支持ISO 14229 |
| DoIP协议 | doipclient | 1.2.1 | DoIP客户端库，支持ISO 13400 |
| 日志框架 | logging | 内置 | 标准日志库，支持分级、格式化 |
| 配置解析 | PyYAML | 6.0+ | YAML格式配置文件支持 |
| 系统监控 | psutil | 5.9+ | CPU、内存、磁盘等资源监控 |
| 加密通信 | ssl | 内置 | TLS加密通信支持 |
| 数据校验 | hashlib | 内置 | MD5、SHA256等校验算法 |
| 数据验证 | pydantic | 2.0+ | 数据模型验证和序列化 |
| 单元测试 | pytest | 7.0+ | 标准测试框架 |

## **1.3 实现设计文档**

### **1.3.1 核心类设计**

#### **1. ServerClient（服务器客户端）**

```python
class ServerClient:
    """管理与Web服务器的连接和通信"""
    
    def __init__(self, config: dict):
        """初始化服务器客户端
        
        Args:
            config: 包含server_url、port、device_id、tls_config等配置
        """
        pass
    
    async def connect(self) -> bool:
        """连接服务器，建立TLS加密通道
        
        Returns:
            连接成功返回True，失败返回False
        """
        pass
    
    async def disconnect(self):
        """断开与服务器的连接"""
        pass
    
    async def send_command(self, command: dict) -> dict:
        """发送指令到服务器并等待响应
        
        Args:
            command: 指令字典，包含cmd_type、payload等
        
        Returns:
            服务器响应字典
        """
        pass
    
    async def receive_task(self) -> Optional[dict]:
        """接收服务器下发的任务指令
        
        Returns:
            任务指令字典，无任务时返回None
        """
        pass
    
    async def report_result(self, task_id: str, result: dict):
        """上报任务执行结果
        
        Args:
            task_id: 任务ID
            result: 执行结果字典
        """
        pass
    
    async def report_progress(self, task_id: str, progress: dict):
        """上报刷写进度
        
        Args:
            task_id: 任务ID
            progress: 进度信息字典
        """
        pass
    
    async def report_status(self, status: dict):
        """上报设备状态
        
        Args:
            status: 设备状态字典
        """
        pass
    
    async def report_alert(self, alert: dict):
        """上报告警事件
        
        Args:
            alert: 告警事件字典
        """
        pass
    
    def is_connected(self) -> bool:
        """检查连接状态
        
        Returns:
            已连接返回True，否则返回False
        """
        pass
```

#### **2. HeartbeatManager（心跳管理器）**

```python
class HeartbeatManager:
    """管理与服务器的心跳保活机制"""
    
    def __init__(self, server_client: ServerClient, interval: int = 30):
        """初始化心跳管理器
        
        Args:
            server_client: 服务器客户端实例
            interval: 心跳间隔，单位秒，默认30秒
        """
        pass
    
    async def start(self):
        """启动心跳发送任务"""
        pass
    
    async def stop(self):
        """停止心跳发送任务"""
        pass
    
    def on_heartbeat_timeout(self, callback: Callable):
        """注册心跳超时回调函数
        
        Args:
            callback: 心跳超时时调用的回调函数
        """
        pass
```

#### **3. TaskEngine（任务执行引擎）**

```python
class TaskEngine:
    """诊断和刷写任务的调度与执行引擎"""
    
    def __init__(self, vehicle_comm: 'VehicleCommunicator', 
                 server_client: ServerClient,
                 config: dict):
        """初始化任务引擎
        
        Args:
            vehicle_comm: 车辆通信模块实例
            server_client: 服务器客户端实例
            config: 任务执行配置
        """
        pass
    
    async def start(self):
        """启动任务引擎，开始监听和处理任务"""
        pass
    
    async def stop(self):
        """停止任务引擎"""
        pass
    
    async def submit_task(self, task: dict) -> str:
        """提交任务到队列
        
        Args:
            task: 任务指令字典
        
        Returns:
            任务ID
        """
        pass
    
    async def cancel_task(self, task_id: str) -> bool:
        """取消指定任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            取消成功返回True，失败返回False
        """
        pass
    
    def get_task_status(self, task_id: str) -> Optional[dict]:
        """获取任务状态
        
        Args:
            task_id: 任务ID
        
        Returns:
            任务状态字典，任务不存在返回None
        """
        pass
```

#### **4. TaskQueue（任务队列）**

```python
class TaskQueue:
    """支持优先级的任务队列"""
    
    def __init__(self, max_size: int = 100):
        """初始化任务队列
        
        Args:
            max_size: 队列最大容量
        """
        pass
    
    async def put(self, task: dict, priority: str = 'normal'):
        """将任务加入队列
        
        Args:
            task: 任务字典
            priority: 优先级，枚举值：high、normal、low
        """
        pass
    
    async def get(self) -> dict:
        """从队列取出优先级最高的任务
        
        Returns:
            任务字典
        """
        pass
    
    def remove(self, task_id: str) -> bool:
        """移除指定任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            移除成功返回True，失败返回False
        """
        pass
    
    def size(self) -> int:
        """获取队列大小
        
        Returns:
            队列中任务数量
        """
        pass
```

#### **6. VehicleCommunicator（车辆通信器）**

```python
class VehicleCommunicator:
    """管理与车辆的通信，支持CAN和DoIP"""
    
    def __init__(self, config: dict):
        """初始化车辆通信器
        
        Args:
            config: 包含can_config、doip_config等配置
        """
        pass
    
    async def initialize(self) -> bool:
        """初始化通信接口
        
        Returns:
            初始化成功返回True，失败返回False
        """
        pass
    
    async def shutdown(self):
        """关闭通信接口"""
        pass
    
    async def send_diagnostic_request(self, ecu_id: int, 
                                     service: int, data: bytes,
                                     communication_type: str = 'can',
                                     timeout: float = 2.0) -> bytes:
        """发送诊断请求并等待响应
        
        Args:
            ecu_id: 目标ECU的CAN ID或IP地址
            service: UDS服务ID
            data: 服务数据字节
            communication_type: 通信类型，can或ethernet
            timeout: 超时时间，单位秒
        
        Returns:
            响应数据字节
        
        Raises:
            CommunicationError: 通信失败
            TimeoutError: 响应超时
        """
        pass
    
    def get_can_connection(self) -> 'CANConnection':
        """获取CAN连接实例
        
        Returns:
            CANConnection实例
        """
        pass
    
    def get_doip_connection(self) -> 'DoIPConnection':
        """获取DoIP连接实例
        
        Returns:
            DoIPConnection实例
        """
        pass
    
    def get_interface_status(self) -> dict:
        """获取通信接口状态
        
        Returns:
            包含can_status、doip_status的状态字典
        """
        pass
```

#### **7. CANConnection（CAN连接）**

```python
class CANConnection:
    """CAN总线连接，封装python-can和udsoncan"""
    
    def __init__(self, interface: str = 'can0', 
                 bitrate: int = 500000,
                 config: dict = None):
        """初始化CAN连接
        
        Args:
            interface: SocketCAN接口名称，如can0
            bitrate: 波特率，默认500kbps
            config: udsoncan配置
        """
        pass
    
    async def open(self) -> bool:
        """打开CAN连接，初始化python-can和udsoncan
        
        Returns:
            打开成功返回True，失败返回False
        """
        pass
    
    async def close(self):
        """关闭CAN连接"""
        pass
    
    def get_uds_client(self) -> 'UDSClient':
        """获取udsoncan UDS客户端实例
        
        Returns:
            udsoncan.Client实例
        """
        pass
    
    async def change_session(self, session_type: int) -> bool:
        """切换诊断会话类型
        
        Args:
            session_type: 会话类型（0x01默认、0x03编程等）
        
        Returns:
            切换成功返回True
        """
        pass
    
    async def security_access(self, level: int = 1) -> bool:
        """执行安全访问
        
        Args:
            level: 安全等级
        
        Returns:
            解锁成功返回True
        """
        pass
    
    async def read_data_by_identifier(self, did: int) -> bytes:
        """读取数据ByID（SID 0x22）
        
        Args:
            did: 数据标识符
        
        Returns:
            读取的数据
        """
        pass
    
    async def write_data_by_identifier(self, did: int, data: bytes) -> bool:
        """写入数据ByID（SID 0x2E）
        
        Args:
            did: 数据标识符
            data: 待写入数据
        
        Returns:
            写入成功返回True
        """
        pass
    
    async def read_dtc_information(self, mask: int = 0xFF) -> list:
        """读取DTC信息（SID 0x19）
        
        Args:
            mask: 状态掩码
        
        Returns:
            DTC列表
        """
        pass
    
    async def clear_diagnostic_information(self) -> bool:
        """清除诊断信息（SID 0x14）
        
        Returns:
            清除成功返回True
        """
        pass
    
    async def request_download(self, address: int, size: int) -> bool:
        """请求下载（SID 0x34）
        
        Args:
            address: 内存地址
            size: 数据大小
        
        Returns:
            请求成功返回True
        """
        pass
    
    async def transfer_data(self, block_number: int, data: bytes) -> bool:
        """传输数据（SID 0x36）
        
        Args:
            block_number: 块序号
            data: 数据字节
        
        Returns:
            传输成功返回True
        """
        pass
    
    async def request_transfer_exit(self) -> bool:
        """请求传输退出（SID 0x37）
        
        Returns:
            退出成功返回True
        """
        pass
    
    async def routine_control(self, routine_id: int, 
                             action: int, data: bytes = b'') -> bytes:
        """例程控制（SID 0x31）
        
        Args:
            routine_id: 例程ID
            action: 动作类型（1启动、2停止、3请求结果）
            data: 例程数据
        
        Returns:
            例程响应数据
        """
        pass
    
    def get_error_stats(self) -> dict:
        """获取CAN错误统计
        
        Returns:
            包含error_frames、bus_off等统计信息
        """
        pass
```

#### **8. DoIPConnection（DoIP连接）**

```python
class DoIPConnection:
    """DoIP连接，封装doipclient"""
    
    def __init__(self, ip_address: str, port: int = 13400,
                 config: dict = None):
        """初始化DoIP连接
        
        Args:
            ip_address: ECU的IP地址
            port: DoIP端口，默认13400
            config: doipclient配置
        """
        pass
    
    async def open(self) -> bool:
        """打开DoIP连接
        
        Returns:
            打开成功返回True，失败返回False
        """
        pass
    
    async def close(self):
        """关闭DoIP连接"""
        pass
    
    def get_doip_client(self) -> 'DoIPClient':
        """获取doipclient实例
        
        Returns:
            doipclient实例
        """
        pass
    
    async def send_diagnostic_request(self, service: int, 
                                     data: bytes,
                                     timeout: float = 2.0) -> bytes:
        """发送诊断请求
        
        Args:
            service: UDS服务ID
            data: 服务数据
            timeout: 超时时间
        
        Returns:
            响应数据
        """
        pass
    
    async def routing_activation(self, activation_type: int = 0) -> bool:
        """路由激活
        
        Args:
            activation_type: 激活类型
        
        Returns:
            激活成功返回True
        """
        pass
```

#### **10. FlashFileParser（刷写文件解析器）**

```python
class FlashFileParser:
    """刷写文件解析器，支持S19、HEX、BIN格式"""
    
    @staticmethod
    def parse(file_path: str, file_format: str) -> List[dict]:
        """解析刷写文件
        
        Args:
            file_path: 文件路径
            file_format: 文件格式，s19、hex或bin
        
        Returns:
            内存块列表，每个块包含address、data、checksum
        """
        pass
    
    @staticmethod
    def parse_s19(content: str) -> List[dict]:
        """解析S19格式文件
        
        Args:
            content: 文件内容
        
        Returns:
            内存块列表
        """
        pass
    
    @staticmethod
    def parse_hex(content: str) -> List[dict]:
        """解析HEX格式文件
        
        Args:
            content: 文件内容
        
        Returns:
            内存块列表
        """
        pass
    
    @staticmethod
    def validate_checksum(blocks: List[dict], 
                         expected: str) -> bool:
        """验证文件校验和
        
        Args:
            blocks: 内存块列表
            expected: 期望的校验和（MD5或SHA256）
        
        Returns:
            校验通过返回True，失败返回False
        """
        pass
```

#### **11. StateManager（状态管理器）**

```python
class StateManager:
    """设备状态管理和监控"""
    
    def __init__(self, server_client: ServerClient, 
                 report_interval: int = 60):
        """初始化状态管理器
        
        Args:
            server_client: 服务器客户端实例
            report_interval: 状态上报间隔，单位秒
        """
        pass
    
    async def start(self):
        """启动状态监控和上报任务"""
        pass
    
    async def stop(self):
        """停止状态监控"""
        pass
    
    def get_device_status(self) -> dict:
        """获取设备完整状态
        
        Returns:
            包含online_status、current_tasks、hardware_status等的状态字典
        """
        pass
    
    def get_hardware_status(self) -> dict:
        """获取硬件状态
        
        Returns:
            包含can_interface、ethernet_interface、cpu_usage等的状态字典
        """
        pass
    
    def update_task_status(self, task_id: str, status: str):
        """更新任务状态
        
        Args:
            task_id: 任务ID
            status: 任务状态
        """
        pass
```

#### **12. HardwareMonitor（硬件监控器）**

```python
class HardwareMonitor:
    """硬件资源监控"""
    
    @staticmethod
    def get_cpu_usage() -> float:
        """获取CPU使用率
        
        Returns:
            CPU使用率百分比（0-100）
        """
        pass
    
    @staticmethod
    def get_memory_usage() -> dict:
        """获取内存使用情况
        
        Returns:
            包含total、used、percent的字典
        """
        pass
    
    @staticmethod
    def get_disk_usage() -> dict:
        """获取磁盘使用情况
        
        Returns:
            包含total、used、percent的字典
        """
        pass
    
    @staticmethod
    def get_network_stats() -> dict:
        """获取网络统计信息
        
        Returns:
            包含bytes_sent、bytes_recv、errors等的字典
        """
        pass
```

#### **13. AlertManager（告警管理器）**

```python
class AlertManager:
    """告警事件管理"""
    
    def __init__(self, server_client: ServerClient):
        """初始化告警管理器
        
        Args:
            server_client: 服务器客户端实例
        """
        pass
    
    async def report_alert(self, event_type: str, severity: str,
                          source: str, message: str, 
                          details: dict = None):
        """上报告警事件
        
        Args:
            event_type: 事件类型
            severity: 严重程度
            source: 告警来源
            message: 告警描述
            details: 告警详情
        """
        pass
```

#### **14. AuditLogger（审计日志器）**

```python
class AuditLogger:
    """操作审计日志记录"""
    
    def __init__(self, log_dir: str = './logs/audit'):
        """初始化审计日志器
        
        Args:
            log_dir: 审计日志目录
        """
        pass
    
    def log_operation(self, operation: str, task_id: str = None,
                     ecu_id: int = None, user: str = None,
                     result: str = None, details: dict = None):
        """记录操作审计日志
        
        Args:
            operation: 操作类型
            task_id: 任务ID
            ecu_id: ECU标识
            user: 操作用户
            result: 操作结果
            details: 操作详情
        """
        pass
```

#### **15. ConfigManager（配置管理器）**

```python
class ConfigManager:
    """设备配置管理"""
    
    def __init__(self, config_file: str = './config/device.yaml'):
        """初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        pass
    
    def load(self) -> dict:
        """加载配置文件
        
        Returns:
            配置字典
        """
        pass
    
    def update(self, new_config: dict):
        """更新配置（运行时动态更新）
        
        Args:
            new_config: 新配置字典
        """
        pass
    
    def get(self, key: str, default=None):
        """获取配置项
        
        Args:
            key: 配置键，支持点分隔符（如server.url）
            default: 默认值
        
        Returns:
            配置值
        """
        pass
```

### **1.3.2 主程序流程**

```python
# main.py
async def main():
    """主程序入口"""
    
    # 1. 加载配置
    config_manager = ConfigManager()
    config = config_manager.load()
    
    # 2. 初始化日志
    logger = Logger(config['logging'])
    audit_logger = AuditLogger(config['audit'])
    
    # 3. 初始化服务器通信
    server_client = ServerClient(config['server'])
    await server_client.connect()
    
    # 4. 初始化车辆通信
    vehicle_comm = VehicleCommunicator(config['vehicle'])
    await vehicle_comm.initialize()
    
    # 5. 初始化状态管理
    state_manager = StateManager(server_client, config['state'])
    alert_manager = AlertManager(server_client)
    
    # 6. 初始化任务引擎
    task_engine = TaskEngine(vehicle_comm, server_client, config['task'])
    
    # 7. 初始化心跳管理
    heartbeat = HeartbeatManager(server_client, config['heartbeat']['interval'])
    
    # 8. 启动各模块
    await heartbeat.start()
    await state_manager.start()
    await task_engine.start()
    
    # 9. 主循环等待
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        # 10. 优雅关闭
        await task_engine.stop()
        await state_manager.stop()
        await heartbeat.stop()
        await vehicle_comm.shutdown()
        await server_client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
```

# **2. 接口设计**

## **2.1 总体设计**

本组件与外部系统的接口分为三类：

1. **服务器接口**：基于TCP/TLS的JSON-RPC协议，用于与Web服务器通信
2. **车辆接口**：基于CAN或车载以太网的UDS协议，用于与车辆ECU通信
3. **内部接口**：模块间的Python异步接口，用于组件内部通信

## **2.2 接口清单**

### **2.2.1 服务器接口（JSON-RPC over TCP/TLS）**

#### **接收指令**

**方法：task.submit**
- 方向：服务器 → 本组件
- 描述：服务器下发诊断或刷写任务
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "task.submit",
    "params": {
      "task_id": "uuid",
      "task_type": "diagnose|flash",
      "target_ecu": {
        "name": "engine_ecu",
        "can_id": 1234
      },
      "communication_type": "can|ethernet",
      "service_id": "0x22",  // 诊断任务
      "parameters": [...],
      "timeout": 10,
      "priority": "high|normal|low"
    },
    "id": 1
  }
  ```
- 响应：
  ```json
  {
    "jsonrpc": "2.0",
    "result": {
      "task_id": "uuid",
      "status": "accepted"
    },
    "id": 1
  }
  ```

**方法：task.cancel**
- 方向：服务器 → 本组件
- 描述：取消正在执行的任务
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "task.cancel",
    "params": {
      "task_id": "uuid"
    },
    "id": 2
  }
  ```
- 响应：
  ```json
  {
    "jsonrpc": "2.0",
    "result": {
      "task_id": "uuid",
      "status": "cancelled"
    },
    "id": 2
  }
  ```

**方法：config.update**
- 方向：服务器 → 本组件
- 描述：更新设备配置
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "config.update",
    "params": {
      "config": {
        "heartbeat_interval": 30,
        "log_level": "INFO"
      }
    },
    "id": 3
  }
  ```
- 响应：
  ```json
  {
    "jsonrpc": "2.0",
    "result": {
      "status": "success"
    },
    "id": 3
  }
  ```

#### **上报数据**

**方法：task.result**
- 方向：本组件 → 服务器
- 描述：上报任务执行结果
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "task.result",
    "params": {
      "task_id": "uuid",
      "status": "success|failed|timeout",
      "error_code": "string",
      "error_message": "string",
      "data": {...},
      "execution_time": 1234,
      "timestamp": "2024-01-01T00:00:00Z"
    },
    "id": 4
  }
  ```

**方法：task.progress**
- 方向：本组件 → 服务器
- 描述：上报刷写进度
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "task.progress",
    "params": {
      "task_id": "uuid",
      "progress": 50,
      "status": "transferring",
      "current_block": 10,
      "total_blocks": 20,
      "transfer_rate": 15.5,
      "estimated_time": 60,
      "timestamp": "2024-01-01T00:00:00Z"
    },
    "id": 5
  }
  ```

**方法：device.status**
- 方向：本组件 → 服务器
- 描述：上报设备状态
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "device.status",
    "params": {
      "device_id": "device_001",
      "online_status": "online",
      "current_tasks": [...],
      "hardware_status": {
        "can_interface": "ok",
        "ethernet_interface": "ok",
        "cpu_usage": 25.5,
        "memory_usage": 40.2,
        "disk_usage": 60.0
      },
      "uptime": 3600,
      "timestamp": "2024-01-01T00:00:00Z"
    },
    "id": 6
  }
  ```

**方法：device.alert**
- 方向：本组件 → 服务器
- 描述：上报告警事件
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "device.alert",
    "params": {
      "event_id": "uuid",
      "event_type": "hardware_fault",
      "severity": "critical",
      "source": "can_interface",
      "message": "CAN总线错误帧过多",
      "details": {...},
      "timestamp": "2024-01-01T00:00:00Z"
    },
    "id": 7
  }
  ```

**方法：heartbeat**
- 方向：本组件 ↔ 服务器
- 描述：心跳保活
- 请求参数：
  ```json
  {
    "jsonrpc": "2.0",
    "method": "heartbeat",
    "params": {
      "device_id": "device_001",
      "timestamp": "2024-01-01T00:00:00Z"
    },
    "id": 8
  }
  ```
- 响应：
  ```json
  {
    "jsonrpc": "2.0",
    "result": {
      "status": "ok"
    },
    "id": 8
  }
  ```

### **2.2.2 车辆接口（UDS over CAN/Ethernet）**

#### **诊断服务**

| 服务名称 | SID | 方向 | 描述 |
|---------|-----|------|------|
| 诊断会话控制 | 0x10 | 本组件 → ECU | 建立诊断会话 |
| 安全访问 | 0x27 | 本组件 ↔ ECU | 安全解锁（种子/密钥） |
| 通信控制 | 0x28 | 本组件 → ECU | 控制通信状态 |
| 测试器在线 | 0x3E | 本组件 → ECU | 保持会话活跃 |
| 读取数据ByID | 0x22 | 本组件 → ECU | 读取ECU数据 |
| 写入数据ByID | 0x2E | 本组件 → ECU | 写入ECU数据 |
| 清除诊断信息 | 0x14 | 本组件 → ECU | 清除DTC |
| 读取DTC信息 | 0x19 | 本组件 → ECU | 读取DTC |
| 安全数据传输 | 0x36 | 本组件 → ECU | 传输刷写数据 |
| 请求下载 | 0x34 | 本组件 → ECU | 请求开始刷写 |
| 请求上传 | 0x35 | 本组件 → ECU | 请求读取数据 |
| 传输退出 | 0x37 | 本组件 → ECU | 结束数据传输 |
| 例程控制 | 0x31 | 本组件 → ECU | 执行例程（擦除、校验等） |

#### **通信流程**

1. **建立会话**：发送0x10服务，设置会话类型
2. **安全访问**：发送0x27服务，请求种子，计算密钥，发送密钥
3. **执行诊断**：发送对应诊断服务（0x22、0x19、0x14等）
4. **释放会话**：发送0x10服务，恢复默认会话

### **2.2.3 内部接口（Python异步接口）**

内部接口为模块间的Python方法调用，采用async/await异步模式，详见1.3.1核心类设计。

# **4. 数据模型**

## **4.1 设计目标**

数据模型设计遵循以下原则：

1. **类型安全**：使用Python类型注解（Type Hints）确保类型安全
2. **数据验证**：使用Pydantic库进行数据验证和序列化
3. **不可变性**：关键数据模型采用不可变设计，防止意外修改
4. **可扩展性**：采用继承和组合，支持功能扩展

## **4.2 模型实现**

### **4.2.1 任务相关模型**

```python
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class TaskType(str, Enum):
    """任务类型枚举"""
    DIAGNOSE = "diagnose"
    FLASH = "flash"
    CONFIG = "config"

class TaskPriority(str, Enum):
    """任务优先级枚举"""
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"

class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"

class CommunicationType(str, Enum):
    """通信类型枚举"""
    CAN = "can"
    ETHERNET = "ethernet"

class ECUInfo(BaseModel):
    """ECU信息模型"""
    name: str = Field(..., description="ECU名称")
    can_id: int = Field(..., description="CAN ID", ge=0, lt=0x800)
    description: Optional[str] = Field(None, description="ECU描述")

class TaskCommand(BaseModel):
    """任务指令模型"""
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()), 
                        description="任务ID")
    task_type: TaskType = Field(..., description="任务类型")
    target_ecu: ECUInfo = Field(..., description="目标ECU")
    communication_type: CommunicationType = Field(..., description="通信类型")
    service_id: Optional[str] = Field(None, description="诊断服务ID")
    parameters: Optional[List[Any]] = Field(None, description="诊断参数")
    timeout: int = Field(10, description="超时时间", ge=1, le=300)
    priority: TaskPriority = Field(TaskPriority.NORMAL, description="优先级")

class FlashTaskCommand(TaskCommand):
    """刷写任务指令模型"""
    file_url: Optional[str] = Field(None, description="刷写文件URL")
    file_data: Optional[str] = Field(None, description="刷写文件数据（Base64）")
    file_format: str = Field(..., description="文件格式", 
                            regex="^(s19|hex|bin)$")
    file_checksum: str = Field(..., description="文件校验和")
    security_algorithm: Optional[str] = Field("default", description="安全算法")

class TaskResult(BaseModel):
    """任务结果模型"""
    task_id: str = Field(..., description="任务ID")
    status: TaskStatus = Field(..., description="执行状态")
    error_code: Optional[str] = Field(None, description="错误码")
    error_message: Optional[str] = Field(None, description="错误描述")
    data: Optional[Any] = Field(None, description="诊断数据")
    execution_time: int = Field(..., description="执行耗时（毫秒）")
    timestamp: datetime = Field(default_factory=datetime.utcnow, 
                               description="时间戳")

class FlashProgress(BaseModel):
    """刷写进度模型"""
    task_id: str = Field(..., description="任务ID")
    progress: int = Field(..., description="进度百分比", ge=0, le=100)
    status: str = Field(..., description="刷写状态")
    current_block: Optional[int] = Field(None, description="当前块")
    total_blocks: Optional[int] = Field(None, description="总块数")
    transfer_rate: Optional[float] = Field(None, description="传输速率（KB/s）")
    estimated_time: Optional[int] = Field(None, description="预计剩余时间（秒）")
    error_code: Optional[str] = Field(None, description="错误码")
    error_message: Optional[str] = Field(None, description="错误描述")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
```

### **4.2.2 状态相关模型**

```python
class OnlineStatus(str, Enum):
    """在线状态枚举"""
    ONLINE = "online"
    OFFLINE = "offline"
    BUSY = "busy"

class InterfaceStatus(str, Enum):
    """接口状态枚举"""
    OK = "ok"
    ERROR = "error"
    UNAVAILABLE = "unavailable"

class HardwareStatus(BaseModel):
    """硬件状态模型"""
    can_interface: InterfaceStatus = Field(..., description="CAN接口状态")
    ethernet_interface: InterfaceStatus = Field(..., description="以太网接口状态")
    cpu_usage: float = Field(..., description="CPU使用率", ge=0, le=100)
    memory_usage: float = Field(..., description="内存使用率", ge=0, le=100)
    disk_usage: float = Field(..., description="磁盘使用率", ge=0, le=100)

class CommunicationStats(BaseModel):
    """通信统计模型"""
    can_error_count: int = Field(0, description="CAN错误计数")
    ethernet_error_count: int = Field(0, description="以太网错误计数")
    total_tasks: int = Field(0, description="总任务数")
    success_tasks: int = Field(0, description="成功任务数")
    failed_tasks: int = Field(0, description="失败任务数")

class DeviceStatus(BaseModel):
    """设备状态模型"""
    device_id: str = Field(..., description="设备ID")
    online_status: OnlineStatus = Field(..., description="在线状态")
    current_tasks: List[str] = Field(default_factory=list, description="当前任务列表")
    hardware_status: HardwareStatus = Field(..., description="硬件状态")
    communication_stats: CommunicationStats = Field(..., description="通信统计")
    uptime: int = Field(..., description="运行时长（秒）")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
```

### **4.2.3 告警相关模型**

```python
class EventType(str, Enum):
    """事件类型枚举"""
    HARDWARE_FAULT = "hardware_fault"
    COMMUNICATION_ERROR = "communication_error"
    TASK_FAILED = "task_failed"
    RESOURCE_WARNING = "resource_warning"

class Severity(str, Enum):
    """严重程度枚举"""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"

class AlertEvent(BaseModel):
    """告警事件模型"""
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()),
                         description="事件ID")
    event_type: EventType = Field(..., description="事件类型")
    severity: Severity = Field(..., description="严重程度")
    source: str = Field(..., description="告警来源")
    message: str = Field(..., description="告警描述")
    details: Optional[Dict[str, Any]] = Field(None, description="告警详情")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
```

### **4.2.4 协议相关模型**

```python
class UDSRequest(BaseModel):
    """UDS请求模型"""
    sid: int = Field(..., description="服务ID", ge=0, lt=0x100)
    data: bytes = Field(b'', description="服务数据")
    
    class Config:
        arbitrary_types_allowed = True

class UDSResponse(BaseModel):
    """UDS响应模型"""
    positive_response: bool = Field(..., description="是否为肯定响应")
    sid: int = Field(..., description="响应服务ID")
    data: bytes = Field(b'', description="响应数据")
    
    class Config:
        arbitrary_types_allowed = True

class MemoryBlock(BaseModel):
    """内存块模型"""
    address: int = Field(..., description="起始地址")
    data: bytes = Field(..., description="数据字节")
    checksum: Optional[str] = Field(None, description="校验和")
    
    class Config:
        arbitrary_types_allowed = True

class DTCInfo(BaseModel):
    """DTC信息模型"""
    dtc_code: str = Field(..., description="DTC码")
    status: int = Field(..., description="状态字节")
    occurrence_count: int = Field(0, description="发生次数")
    description: Optional[str] = Field(None, description="故障描述")
```

### **4.2.5 配置相关模型**

```python
class ServerConfig(BaseModel):
    """服务器配置模型"""
    url: str = Field(..., description="服务器URL")
    port: int = Field(..., description="服务器端口", ge=1, le=65535)
    device_id: str = Field(..., description="设备ID")
    tls_enabled: bool = Field(True, description="是否启用TLS")
    cert_file: Optional[str] = Field(None, description="证书文件路径")
    key_file: Optional[str] = Field(None, description="私钥文件路径")

class CANConfig(BaseModel):
    """CAN配置模型"""
    interface: str = Field("can0", description="接口名称")
    bitrate: int = Field(500000, description="波特率")
    receive_timeout: float = Field(2.0, description="接收超时（秒）")

class EthernetConfig(BaseModel):
    """以太网配置模型"""
    interface: str = Field("eth0", description="接口名称")
    ip_address: Optional[str] = Field(None, description="IP地址")
    port: int = Field(13400, description="DoIP端口")

class LoggingConfig(BaseModel):
    """日志配置模型"""
    level: str = Field("INFO", description="日志级别")
    log_dir: str = Field("./logs", description="日志目录")
    max_file_size: int = Field(10485760, description="最大文件大小（字节）")
    backup_count: int = Field(5, description="备份文件数量")

class DeviceConfig(BaseModel):
    """设备配置模型"""
    server: ServerConfig = Field(..., description="服务器配置")
    can: CANConfig = Field(..., description="CAN配置")
    ethernet: EthernetConfig = Field(..., description="以太网配置")
    logging: LoggingConfig = Field(..., description="日志配置")
    heartbeat_interval: int = Field(30, description="心跳间隔（秒）")
    status_report_interval: int = Field(60, description="状态上报间隔（秒）")
```
