"""生产环境诊断任务示例

演示如何执行各种诊断任务:
1. 读取车辆信息(VIN、软件版本等)
2. 读取/清除DTC
3. 安全访问
4. 例程控制
5. 批量诊断
"""

import asyncio
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.config_manager import ConfigManager
from src.logging.logger import Logger
from src.logging.audit_logger import AuditLogger
from src.vehicle.can_connection import CANConnection
from src.models.task_models import TaskCommand, TaskType, TaskPriority, ECUInfo, CommunicationType


class DiagnosticTaskExecutor:
    """诊断任务执行器"""
    
    def __init__(self, config_file: str = './config/device.yaml'):
        self.config = ConfigManager(config_file).load()
        self.logger = Logger(
            name='diag_executor',
            level='INFO',
            log_dir='./logs'
        )
        self.audit_logger = AuditLogger(log_dir='./logs/audit')
        self.can_conn = None
    
    async def initialize(self):
        """初始化连接"""
        can_config = self.config['can']
        
        self.can_conn = CANConnection(
            interface=can_config['channel'],
            bustype=can_config['interface'],
            request_id=can_config['request_id'],
            response_id=can_config['response_id']
        )
        
        self.can_conn.open_bus()
        self.can_conn.connect()
        
        self.logger.info("诊断执行器初始化完成")
    
    async def shutdown(self):
        """关闭连接"""
        if self.can_conn:
            await self.can_conn.close()
            self.logger.info("诊断执行器已关闭")
    
    async def execute_task(self, task: TaskCommand) -> dict:
        """执行诊断任务
        
        Args:
            task: 任务指令对象
        
        Returns:
            任务结果字典
        """
        start_time = datetime.now()
        task_id = task.task_id
        
        self.logger.info(f"开始执行任务: {task_id}")
        self.audit_logger.log_task(
            task_id=task_id,
            action='start',
            details=task.model_dump()
        )
        
        try:
            result = None
            service_id = task.get_service_id_int()
            params = task.parameters or []
            
            # 根据服务ID执行对应操作
            if service_id == 0x10:
                # 会话控制
                session_type = params[0] if params else 0x01
                result = await self.can_conn.change_session(session_type)
                self.logger.info(f"会话切换: 0x{session_type:02X} -> {result}")
                
            elif service_id == 0x22:
                # 读取数据标识符
                did = params[0] if params else 0
                data = await self.can_conn.read_data_by_identifier_first(did)
                result = {'did': f'0x{did:04X}', 'value': str(data)}
                self.logger.info(f"读取DID 0x{did:04X}: {data}")
                
            elif service_id == 0x2E:
                # 写入数据标识符
                did = params[0] if len(params) > 0 else 0
                data = bytes.fromhex(params[1]) if len(params) > 1 else b''
                result = await self.can_conn.write_data_by_identifier(did, data)
                self.logger.info(f"写入DID 0x{did:04X}: {result}")
                
            elif service_id == 0x27:
                # 安全访问
                level = params[0] if params else 1
                result = await self.can_conn.security_access(level)
                self.logger.info(f"安全访问 Level {level}: {result}")
                
            elif service_id == 0x19:
                # 读取DTC
                client = self.can_conn.get_client()
                status_mask = params[1] if len(params) > 1 else 0xFF
                response = client.get_dtc_by_status_mask(status_mask)
                result = {
                    'dtc_count': len(response.dtcs) if hasattr(response, 'dtcs') else 0,
                    'dtcs': [str(dtc) for dtc in response.dtcs] if hasattr(response, 'dtcs') else []
                }
                self.logger.info(f"读取DTC: {result}")
                
            elif service_id == 0x14:
                # 清除DTC
                client = self.can_conn.get_client()
                status_mask = params[0] if params else 0xFF
                response = client.clear_dtc(status_mask)
                result = {'success': response.positive}
                self.logger.info(f"清除DTC: {result}")
                
            else:
                raise ValueError(f"不支持的服务ID: 0x{service_id:02X}")
            
            # 计算执行时间
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # 记录成功
            task_result = {
                'task_id': task_id,
                'status': 'success',
                'data': result,
                'execution_time': int(execution_time),
                'timestamp': datetime.now().isoformat()
            }
            
            self.audit_logger.log_task(
                task_id=task_id,
                action='complete',
                details={'status': 'success', 'execution_time': execution_time}
            )
            
            return task_result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            task_result = {
                'task_id': task_id,
                'status': 'failed',
                'error_code': 'EXECUTION_ERROR',
                'error_message': str(e),
                'execution_time': int(execution_time),
                'timestamp': datetime.now().isoformat()
            }
            
            self.logger.error(f"任务执行失败: {task_id} - {e}")
            self.audit_logger.log_task(
                task_id=task_id,
                action='failed',
                details={'error': str(e)}
            )
            
            return task_result


async def demo_read_vehicle_info(executor: DiagnosticTaskExecutor):
    """演示: 读取车辆信息"""
    print("\n" + "=" * 70)
    print("场景1: 读取车辆信息")
    print("=" * 70)
    
    ecu = ECUInfo(name='BCM', can_id=0x720)
    
    # 1. 读取VIN
    task1 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x22',
        parameters=[0xF187],
        timeout=5
    )
    result1 = await executor.execute_task(task1)
    print(f"✓ VIN: {result1}")
    
    # 2. 读取软件版本
    task2 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x22',
        parameters=[0xF180],
        timeout=5
    )
    result2 = await executor.execute_task(task2)
    print(f"✓ 软件版本: {result2}")
    
    # 3. 读取硬件版本
    task3 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x22',
        parameters=[0xF18A],
        timeout=5
    )
    result3 = await executor.execute_task(task3)
    print(f"✓ 硬件版本: {result3}")


async def demo_dtc_operations(executor: DiagnosticTaskExecutor):
    """演示: DTC操作"""
    print("\n" + "=" * 70)
    print("场景2: DTC诊断操作")
    print("=" * 70)
    
    ecu = ECUInfo(name='EngineECU', can_id=0x7E0)
    
    # 1. 读取DTC
    task1 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x19',
        parameters=[0x02, 0xFF],
        timeout=5
    )
    result1 = await executor.execute_task(task1)
    print(f"✓ 读取DTC: {result1}")
    
    # 2. 清除DTC (需要先切换会话)
    task2 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x14',
        parameters=[0xFF],
        timeout=5
    )
    result2 = await executor.execute_task(task2)
    print(f"✓ 清除DTC: {result2}")


async def demo_security_access(executor: DiagnosticTaskExecutor):
    """演示: 安全访问"""
    print("\n" + "=" * 70)
    print("场景3: 安全访问解锁")
    print("=" * 70)
    
    ecu = ECUInfo(name='EngineECU', can_id=0x7E0)
    
    # 1. 切换到扩展诊断会话
    task1 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x10',
        parameters=[0x03],
        timeout=2
    )
    result1 = await executor.execute_task(task1)
    print(f"✓ 切换会话: {result1}")
    
    # 2. 安全访问
    task2 = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x27',
        parameters=[0x01],
        timeout=5
    )
    result2 = await executor.execute_task(task2)
    print(f"✓ 安全访问: {result2}")


async def demo_batch_diagnosis(executor: DiagnosticTaskExecutor):
    """演示: 批量诊断"""
    print("\n" + "=" * 70)
    print("场景4: 批量诊断多个ECU")
    print("=" * 70)
    
    # 定义多个ECU
    ecus = [
        ECUInfo(name='EngineECU', can_id=0x7E0),
        ECUInfo(name='BCM', can_id=0x720),
        ECUInfo(name='ABS', can_id=0x760),
    ]
    
    # 批量读取软件版本
    tasks = []
    for ecu in ecus:
        task = TaskCommand(
            task_type=TaskType.DIAGNOSE,
            target_ecu=ecu,
            communication_type=CommunicationType.CAN,
            service_id='0x22',
            parameters=[0xF180],
            timeout=5
        )
        tasks.append(executor.execute_task(task))
    
    # 并发执行
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            print(f"✗ {ecus[i].name}: 失败 - {result}")
        else:
            print(f"✓ {ecus[i].name}: {result}")


async def demo_priority_tasks(executor: DiagnosticTaskExecutor):
    """演示: 任务优先级"""
    print("\n" + "=" * 70)
    print("场景5: 不同优先级的任务")
    print("=" * 70)
    
    ecu = ECUInfo(name='EngineECU', can_id=0x7E0)
    
    # 高优先级: 读取DTC (安全相关)
    task_high = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x19',
        parameters=[0x02, 0xFF],
        priority=TaskPriority.HIGH,
        timeout=5
    )
    
    # 普通优先级: 读取数据
    task_normal = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x22',
        parameters=[0xF180],
        priority=TaskPriority.NORMAL,
        timeout=5
    )
    
    # 低优先级: 批量数据
    task_low = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x22',
        parameters=[0xF190],
        priority=TaskPriority.LOW,
        timeout=5
    )
    
    print(f"高优先级任务: {task_high.task_id}")
    result1 = await executor.execute_task(task_high)
    print(f"  结果: {result1}")
    
    print(f"普通优先级任务: {task_normal.task_id}")
    result2 = await executor.execute_task(task_normal)
    print(f"  结果: {result2}")
    
    print(f"低优先级任务: {task_low.task_id}")
    result3 = await executor.execute_task(task_low)
    print(f"  结果: {result3}")


async def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("       生产环境诊断任务示例")
    print("=" * 70)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    executor = DiagnosticTaskExecutor('./config/device.yaml')
    
    try:
        await executor.initialize()
        
        # 执行各种诊断场景
        await demo_read_vehicle_info(executor)
        await demo_dtc_operations(executor)
        await demo_security_access(executor)
        await demo_batch_diagnosis(executor)
        await demo_priority_tasks(executor)
        
        print("\n" + "=" * 70)
        print("       所有诊断任务执行完成")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        await executor.shutdown()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n用户中断")
