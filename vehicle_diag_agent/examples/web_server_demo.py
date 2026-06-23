"""Web服务器端 - 诊断任务发送示例

演示如何从Web服务器向诊断代理发送诊断任务。
实际生产环境中，这应该是Web服务器的后端API。
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional
import uuid


class DiagnosticTaskSender:
    """诊断任务发送器（Web服务器端）"""
    
    def __init__(self, device_id: str = "device_001"):
        self.device_id = device_id
        self.task_results: Dict[str, Any] = {}
    
    def create_task(self,
                   task_type: str,
                   ecu_name: str,
                   ecu_can_id: int,
                   service_id: str,
                   parameters: list,
                   timeout: int = 10,
                   priority: str = "normal") -> Dict[str, Any]:
        """创建诊断任务
        
        Args:
            task_type: 任务类型 (diagnose/flash/config)
            ecu_name: ECU名称
            ecu_can_id: ECU的CAN ID
            service_id: UDS服务ID (十六进制字符串)
            parameters: 服务参数列表
            timeout: 超时时间(秒)
            priority: 优先级 (high/normal/low)
        
        Returns:
            任务字典
        """
        task = {
            "task_id": f"task-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "task_type": task_type,
            "target_ecu": {
                "name": ecu_name,
                "can_id": hex(ecu_can_id)
            },
            "communication_type": "can",
            "service_id": service_id,
            "parameters": parameters,
            "timeout": timeout,
            "priority": priority,
            "timestamp": datetime.now().isoformat()
        }
        
        return task
    
    async def send_task(self, task: Dict[str, Any]) -> str:
        """发送任务到诊断代理
        
        在实际生产环境中，这里会通过TCP/WebSocket发送到Linux诊断代理
        
        Args:
            task: 任务字典
        
        Returns:
            任务ID
        """
        task_id = task['task_id']
        
        # 模拟发送任务
        print(f"\n📤 发送任务到设备 {self.device_id}")
        print(f"   任务ID: {task_id}")
        print(f"   任务类型: {task['task_type']}")
        print(f"   目标ECU: {task['target_ecu']['name']} (CAN ID: {task['target_ecu']['can_id']})")
        print(f"   服务ID: {task['service_id']}")
        print(f"   参数: {task['parameters']}")
        print(f"   超时: {task['timeout']}秒")
        print(f"   优先级: {task['priority']}")
        
        # 这里实际应该通过ServerClient发送
        # await self.server_client.send_task(self.device_id, task)
        
        return task_id
    
    def receive_result(self, result: Dict[str, Any]):
        """接收任务结果
        
        Args:
            result: 任务结果字典
        """
        task_id = result['task_id']
        self.task_results[task_id] = result
        
        print(f"\n📥 接收任务结果")
        print(f"   任务ID: {task_id}")
        print(f"   状态: {result['status']}")
        print(f"   执行时间: {result['execution_time']}ms")
        
        if result['status'] == 'success':
            print(f"   数据: {result.get('data')}")
        else:
            print(f"   错误: {result.get('error_message')}")


async def demo_web_server_tasks():
    """演示Web服务器发送诊断任务"""
    
    print("\n" + "=" * 70)
    print("       Web服务器端 - 诊断任务发送示例")
    print("=" * 70)
    
    sender = DiagnosticTaskSender(device_id="device_001")
    
    # 场景1: 读取VIN
    print("\n" + "=" * 70)
    print("场景1: 读取车辆识别码(VIN)")
    print("=" * 70)
    
    task1 = sender.create_task(
        task_type="diagnose",
        ecu_name="BCM",
        ecu_can_id=0x720,
        service_id="0x22",
        parameters=["0xF187"],
        timeout=5
    )
    await sender.send_task(task1)
    
    # 模拟接收结果
    sender.receive_result({
        "task_id": task1["task_id"],
        "status": "success",
        "data": {
            "did": "0xF187",
            "value": "LSVAM2180E2123456"
        },
        "execution_time": 125,
        "timestamp": datetime.now().isoformat()
    })
    
    # 场景2: 读取DTC
    print("\n" + "=" * 70)
    print("场景2: 读取诊断故障码(DTC)")
    print("=" * 70)
    
    task2 = sender.create_task(
        task_type="diagnose",
        ecu_name="EngineECU",
        ecu_can_id=0x7E0,
        service_id="0x19",
        parameters=["0x02", "0xFF"],
        timeout=5,
        priority="high"
    )
    await sender.send_task(task2)
    
    sender.receive_result({
        "task_id": task2["task_id"],
        "status": "success",
        "data": {
            "dtc_count": 2,
            "dtcs": ["P0135-00", "P0171-00"]
        },
        "execution_time": 89,
        "timestamp": datetime.now().isoformat()
    })
    
    # 场景3: 清除DTC
    print("\n" + "=" * 70)
    print("场景3: 清除诊断故障码")
    print("=" * 70)
    
    task3 = sender.create_task(
        task_type="diagnose",
        ecu_name="EngineECU",
        ecu_can_id=0x7E0,
        service_id="0x14",
        parameters=["0xFF"],
        timeout=5
    )
    await sender.send_task(task3)
    
    sender.receive_result({
        "task_id": task3["task_id"],
        "status": "success",
        "data": {"success": True},
        "execution_time": 156,
        "timestamp": datetime.now().isoformat()
    })
    
    # 场景4: 安全访问
    print("\n" + "=" * 70)
    print("场景4: 安全访问解锁ECU")
    print("=" * 70)
    
    # 先切换会话
    task4a = sender.create_task(
        task_type="diagnose",
        ecu_name="EngineECU",
        ecu_can_id=0x7E0,
        service_id="0x10",
        parameters=["0x03"],
        timeout=2
    )
    await sender.send_task(task4a)
    
    sender.receive_result({
        "task_id": task4a["task_id"],
        "status": "success",
        "data": True,
        "execution_time": 45,
        "timestamp": datetime.now().isoformat()
    })
    
    # 安全访问
    task4b = sender.create_task(
        task_type="diagnose",
        ecu_name="EngineECU",
        ecu_can_id=0x7E0,
        service_id="0x27",
        parameters=["0x01"],
        timeout=5
    )
    await sender.send_task(task4b)
    
    sender.receive_result({
        "task_id": task4b["task_id"],
        "status": "success",
        "data": True,
        "execution_time": 178,
        "timestamp": datetime.now().isoformat()
    })
    
    # 场景5: 软件刷写
    print("\n" + "=" * 70)
    print("场景5: ECU软件刷写")
    print("=" * 70)
    
    task5 = {
        "task_id": f"flash-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}",
        "task_type": "flash",
        "target_ecu": {
            "name": "EngineECU",
            "can_id": "0x7e0"
        },
        "communication_type": "can",
        "file_url": "http://server/firmware/engine_v2.1.bin",
        "file_format": "bin",
        "file_checksum": "a1b2c3d4e5f6g7h8i9j0",
        "security_algorithm": "default",
        "pre_program_steps": {
            "change_session": "0x02",
            "security_access": "0x01",
            "erase_memory": True
        },
        "post_program_steps": {
            "verify_checksum": True,
            "reset_ecu": True
        },
        "timeout": 300,
        "priority": "high",
        "timestamp": datetime.now().isoformat()
    }
    
    await sender.send_task(task5)
    
    # 刷写进度回调
    print("\n   刷写进度:")
    for progress in [0, 20, 40, 60, 80, 100]:
        print(f"   - {progress}% 完成")
        await asyncio.sleep(0.1)
    
    sender.receive_result({
        "task_id": task5["task_id"],
        "status": "success",
        "data": {
            "bytes_transferred": 1048576,
            "blocks_written": 256,
            "checksum_verified": True
        },
        "execution_time": 45000,
        "timestamp": datetime.now().isoformat()
    })
    
    # 统计信息
    print("\n" + "=" * 70)
    print("任务统计")
    print("=" * 70)
    print(f"总任务数: {len(sender.task_results)}")
    print(f"成功任务: {sum(1 for r in sender.task_results.values() if r['status'] == 'success')}")
    print(f"失败任务: {sum(1 for r in sender.task_results.values() if r['status'] == 'failed')}")
    
    total_time = sum(r['execution_time'] for r in sender.task_results.values())
    print(f"总执行时间: {total_time}ms")
    print(f"平均执行时间: {total_time / len(sender.task_results):.1f}ms")


async def demo_rest_api():
    """演示REST API接口设计"""
    
    print("\n" + "=" * 70)
    print("       REST API 接口设计")
    print("=" * 70)
    
    print("""
诊断任务API端点:

1. 创建诊断任务
   POST /api/v1/devices/{device_id}/tasks
   Body: {
     "task_type": "diagnose",
     "target_ecu": {"name": "EngineECU", "can_id": "0x7e0"},
     "service_id": "0x22",
     "parameters": ["0xF187"],
     "timeout": 10
   }
   Response: {
     "task_id": "task-xxx",
     "status": "pending"
   }

2. 查询任务状态
   GET /api/v1/devices/{device_id}/tasks/{task_id}
   Response: {
     "task_id": "task-xxx",
     "status": "running",
     "progress": 50
   }

3. 获取任务结果
   GET /api/v1/devices/{device_id}/tasks/{task_id}/result
   Response: {
     "task_id": "task-xxx",
     "status": "success",
     "data": {...},
     "execution_time": 125
   }

4. 取消任务
   DELETE /api/v1/devices/{device_id}/tasks/{task_id}

5. 批量创建任务
   POST /api/v1/devices/{device_id}/tasks/batch
   Body: [
     {"task_type": "diagnose", ...},
     {"task_type": "diagnose", ...}
   ]

6. 获取设备任务列表
   GET /api/v1/devices/{device_id}/tasks?status=running&limit=10

WebSocket实时通知:

ws://server/api/v1/devices/{device_id}/events

事件类型:
- task_created: 任务创建
- task_started: 任务开始执行
- task_progress: 任务进度更新
- task_completed: 任务完成
- task_failed: 任务失败
    """)


async def main():
    """主函数"""
    await demo_web_server_tasks()
    await demo_rest_api()
    
    print("\n" + "=" * 70)
    print("       示例完成")
    print("=" * 70)


if __name__ == '__main__':
    asyncio.run(main())
