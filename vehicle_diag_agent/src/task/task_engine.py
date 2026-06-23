"""Task engine for task scheduling and execution."""

import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
import time
from .task_queue import TaskQueue
from ..communication.server_client import ServerClient
from ..vehicle.vehicle_communicator import VehicleCommunicator
from ..state.state_manager import StateManager
from ..logging.logger import Logger
from ..logging.audit_logger import AuditLogger
from ..models.task_models import TaskType, TaskStatus, TaskResult


class TaskEngine:
    """任务执行引擎
    
    管理诊断和刷写任务的调度与执行。
    """
    
    def __init__(self,
                 vehicle_comm: VehicleCommunicator,
                 server_client: ServerClient,
                 state_manager: Optional[StateManager] = None,
                 logger: Optional[Logger] = None,
                 audit_logger: Optional[AuditLogger] = None,
                 config: Optional[Dict[str, Any]] = None):
        """初始化任务引擎
        
        Args:
            vehicle_comm: 车辆通信器实例
            server_client: 服务器客户端实例
            state_manager: 状态管理器实例
            logger: 日志记录器实例
            audit_logger: 审计日志记录器实例
            config: 配置字典
        """
        self.vehicle_comm = vehicle_comm
        self.server_client = server_client
        self.state_manager = state_manager
        self.logger = logger or Logger(name='task_engine')
        self.audit_logger = audit_logger or AuditLogger()
        self.config = config or {}
        
        max_queue_size = self.config.get('queue_max_size', 100)
        self.task_queue = TaskQueue(max_size=max_queue_size)
        
        self.max_concurrent_tasks = self.config.get('max_concurrent_tasks', 3)
        self.default_timeout = self.config.get('task_timeout', 10)
        
        self._task: Optional[asyncio.Task] = None
        self._is_running = False
        self._active_tasks: Dict[str, asyncio.Task] = {}
    
    async def start(self) -> None:
        """启动任务引擎，开始监听和处理任务"""
        if self._is_running:
            return
        
        self._is_running = True
        self._task = asyncio.create_task(self._task_loop())
        
        self.logger.info("Task engine started")
    
    async def stop(self) -> None:
        """停止任务引擎"""
        self._is_running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        for task_id, task in self._active_tasks.items():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
        self._active_tasks.clear()
        
        self.logger.info("Task engine stopped")
    
    async def _task_loop(self) -> None:
        """任务处理循环"""
        while self._is_running:
            try:
                task_data = await self.task_queue.get(timeout=1.0)
                
                if task_data:
                    await self._execute_task(task_data)
                
                while len(self._active_tasks) < self.max_concurrent_tasks:
                    task_data = await self.task_queue.get(timeout=0.1)
                    if task_data:
                        await self._execute_task(task_data)
                    else:
                        break
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Task loop error: {e}")
                await asyncio.sleep(1)
    
    async def _execute_task(self, task_data: Dict[str, Any]) -> None:
        """执行任务
        
        Args:
            task_data: 任务数据字典
        """
        task_id = task_data.get('task_id')
        task_type = task_data.get('task_type')
        
        if self.state_manager:
            self.state_manager.update_task_status(task_id, 'running')
        
        start_time = time.time()
        
        try:
            if task_type == TaskType.DIAGNOSE.value:
                result = await self._execute_diagnose_task(task_data)
            elif task_type == TaskType.FLASH.value:
                result = await self._execute_flash_task(task_data)
            else:
                raise ValueError(f"Unknown task type: {task_type}")
            
            execution_time = int((time.time() - start_time) * 1000)
            
            task_result = TaskResult(
                task_id=task_id,
                status=TaskStatus.SUCCESS,
                data=result,
                execution_time=execution_time
            )
            
            if self.state_manager:
                self.state_manager.update_task_status(task_id, 'success')
            
            self.logger.info(f"Task {task_id} completed successfully")
            
        except asyncio.TimeoutError:
            execution_time = int((time.time() - start_time) * 1000)
            
            task_result = TaskResult(
                task_id=task_id,
                status=TaskStatus.TIMEOUT,
                error_code='TIMEOUT',
                error_message='Task execution timeout',
                execution_time=execution_time
            )
            
            if self.state_manager:
                self.state_manager.update_task_status(task_id, 'timeout')
            
            self.logger.warn(f"Task {task_id} timeout")
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            
            task_result = TaskResult(
                task_id=task_id,
                status=TaskStatus.FAILED,
                error_code='FAILED',
                error_message=str(e),
                execution_time=execution_time
            )
            
            if self.state_manager:
                self.state_manager.update_task_status(task_id, 'failed')
            
            self.logger.error(f"Task {task_id} failed: {e}")
        
        try:
            await self.server_client.report_result(task_id, task_result.dict())
        except Exception:
            pass
    
    async def _execute_diagnose_task(self, task_data: Dict[str, Any]) -> Any:
        """执行诊断任务
        
        Args:
            task_data: 任务数据
        
        Returns:
            诊断结果
        """
        target_ecu = task_data.get('target_ecu', {})
        communication_type = task_data.get('communication_type', 'can')
        service_id = task_data.get('service_id')
        parameters = task_data.get('parameters', [])
        timeout = task_data.get('timeout', self.default_timeout)
        
        ecu_id = target_ecu.get('can_id') or target_ecu.get('ip_address')
        
        if not service_id:
            raise ValueError("Missing service_id")
        
        service_id_int = int(service_id, 16) if isinstance(service_id, str) else service_id
        
        can_conn = self.vehicle_comm.get_can_connection()
        doip_conn = self.vehicle_comm.get_doip_connection()
        
        if communication_type == 'can' and can_conn:
            return await self._execute_can_diagnose(
                can_conn, service_id_int, parameters, timeout
            )
        elif communication_type == 'ethernet' and doip_conn:
            return await self._execute_doip_diagnose(
                doip_conn, service_id_int, parameters, timeout
            )
        else:
            raise ValueError(f"Unsupported communication type: {communication_type}")
    
    async def _execute_can_diagnose(self,
                                   can_conn,
                                   service_id: int,
                                   parameters: list,
                                   timeout: float) -> Any:
        """执行CAN诊断
        
        Args:
            can_conn: CAN连接
            service_id: 服务ID
            parameters: 参数列表
            timeout: 超时时间
        
        Returns:
            诊断结果
        """
        if service_id == 0x10:
            session_type = parameters[0] if parameters else 0x01
            return await can_conn.change_session(session_type)
        
        elif service_id == 0x22:
            did = parameters[0] if parameters else 0
            data = await can_conn.read_data_by_identifier(did)
            return {'did': did, 'data': data.hex()}
        
        elif service_id == 0x2E:
            did = parameters[0] if len(parameters) > 0 else 0
            data = bytes.fromhex(parameters[1]) if len(parameters) > 1 else b''
            return await can_conn.write_data_by_identifier(did, data)
        
        elif service_id == 0x19:
            mask = parameters[0] if parameters else 0xFF
            dtcs = await can_conn.read_dtc_information(mask=mask)
            return {'dtcs': dtcs}
        
        elif service_id == 0x14:
            return await can_conn.clear_diagnostic_information()
        
        elif service_id == 0x3E:
            return await can_conn.tester_present()
        
        else:
            raise ValueError(f"Unsupported service: {hex(service_id)}")
    
    async def _execute_doip_diagnose(self,
                                    doip_conn,
                                    service_id: int,
                                    parameters: list,
                                    timeout: float) -> Any:
        """执行DoIP诊断
        
        Args:
            doip_conn: DoIP连接
            service_id: 服务ID
            parameters: 参数列表
            timeout: 超时时间
        
        Returns:
            诊断结果
        """
        if service_id == 0x10:
            session_type = parameters[0] if parameters else 0x01
            return await doip_conn.change_session(session_type)
        
        elif service_id == 0x22:
            did = parameters[0] if parameters else 0
            data = await doip_conn.read_data_by_identifier(did)
            return {'did': did, 'data': data.hex()}
        
        elif service_id == 0x2E:
            did = parameters[0] if len(parameters) > 0 else 0
            data = bytes.fromhex(parameters[1]) if len(parameters) > 1 else b''
            return await doip_conn.write_data_by_identifier(did, data)
        
        elif service_id == 0x19:
            mask = parameters[0] if parameters else 0xFF
            dtcs = await doip_conn.read_dtc_information(mask=mask)
            return {'dtcs': dtcs}
        
        elif service_id == 0x14:
            return await doip_conn.clear_diagnostic_information()
        
        elif service_id == 0x3E:
            return await doip_conn.tester_present()
        
        else:
            raise ValueError(f"Unsupported service: {hex(service_id)}")
    
    async def _execute_flash_task(self, task_data: Dict[str, Any]) -> Any:
        """执行刷写任务（简化版本）
        
        Args:
            task_data: 任务数据
        
        Returns:
            刷写结果
        """
        task_id = task_data.get('task_id')
        
        await self.server_client.report_progress(task_id, {
            'progress': 0,
            'status': 'preparing'
        })
        
        await asyncio.sleep(1)
        
        await self.server_client.report_progress(task_id, {
            'progress': 50,
            'status': 'transferring'
        })
        
        await asyncio.sleep(1)
        
        await self.server_client.report_progress(task_id, {
            'progress': 100,
            'status': 'success'
        })
        
        return {'status': 'success'}
    
    async def submit_task(self, task: Dict[str, Any]) -> str:
        """提交任务到队列
        
        Args:
            task: 任务字典
        
        Returns:
            任务ID
        """
        from ..models.task_models import TaskPriority
        
        task_id = task.get('task_id')
        priority_str = task.get('priority', 'normal')
        priority = TaskPriority(priority_str)
        
        success = await self.task_queue.put(task, priority)
        
        if success:
            self.logger.info(f"Task {task_id} submitted with priority {priority}")
            return task_id
        else:
            raise RuntimeError("Task queue is full")
    
    async def cancel_task(self, task_id: str) -> bool:
        """取消指定任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            取消成功返回True，失败返回False
        """
        if task_id in self._active_tasks:
            task = self._active_tasks[task_id]
            task.cancel()
            return True
        
        return self.task_queue.remove(task_id)
    
    def get_task_status(self, task_id: str) -> Optional[str]:
        """获取任务状态
        
        Args:
            task_id: 任务ID
        
        Returns:
            任务状态，任务不存在返回None
        """
        if task_id in self._active_tasks:
            return 'running'
        
        task = self.task_queue.get_task(task_id)
        if task:
            return 'pending'
        
        return None
    
    def get_queue_size(self) -> int:
        """获取队列大小
        
        Returns:
            队列中任务数量
        """
        return self.task_queue.size()
    
    def is_running(self) -> bool:
        """检查是否正在运行
        
        Returns:
            正在运行返回True
        """
        return self._is_running
    
    def __repr__(self) -> str:
        return (f"TaskEngine(is_running={self._is_running}, "
                f"queue_size={self.get_queue_size()}, "
                f"active_tasks={len(self._active_tasks)})")
