"""Main entry point for the vehicle diagnostic agent."""

import asyncio
import signal
import sys
import logging
import logging.config
from typing import Optional
from src.config import ConfigManager
from src.logging import Logger, AuditLogger
from src.communication import ServerClient, HeartbeatManager
from src.vehicle import VehicleCommunicator
from src.state import StateManager, HardwareMonitor, AlertManager
from src.task import TaskEngine


class VehicleDiagAgent:
    """车辆诊断代理主类
    
    集成所有模块，管理整个系统的生命周期。
    """
    
    def __init__(self, config_file: str = './config/device.yaml'):
        """初始化诊断代理
        
        Args:
            config_file: 配置文件路径
        """
        self.config_manager = ConfigManager(config_file)
        self.config = self.config_manager.load()
        
        self.logger: Optional[Logger] = None
        self.audit_logger: Optional[AuditLogger] = None
        self.server_client: Optional[ServerClient] = None
        self.heartbeat_manager: Optional[HeartbeatManager] = None
        self.vehicle_comm: Optional[VehicleCommunicator] = None
        self.alert_manager: Optional[AlertManager] = None
        self.state_manager: Optional[StateManager] = None
        self.task_engine: Optional[TaskEngine] = None
        
        self._is_running = False
    
    async def initialize(self) -> None:
        """初始化所有模块"""
        logging_config = self.config.get('logging', {})
        self.logger = Logger(
            name='vehicle_diag_agent',
            level=logging_config.get('level', 'INFO'),
            log_dir=logging_config.get('log_dir', './logs'),
            max_file_size=logging_config.get('max_file_size', 10485760),
            backup_count=logging_config.get('backup_count', 5)
        )
        
        self.audit_logger = AuditLogger(
            log_dir=logging_config.get('log_dir', './logs') + '/audit'
        )
        
        self.logger.info("Initializing vehicle diagnostic agent...")
        
        server_config = self.config.get('server', {})
        self.server_client = ServerClient(server_config)
        
        await self.server_client.connect()
        self.logger.info(f"Connected to server: {server_config.get('url')}:{server_config.get('port')}")
        
        vehicle_config = {
            'can': self.config.get('can', {}),
            'doip': self.config.get('doip', {}),
            'default_type': 'can'
        }
        self.vehicle_comm = VehicleCommunicator(vehicle_config)
        
        await self.vehicle_comm.initialize()
        self.logger.info("Vehicle communicator initialized")
        
        self.alert_manager = AlertManager(self.server_client)
        
        state_config = self.config.get('state', {})
        self.state_manager = StateManager(
            server_client=self.server_client,
            vehicle_comm=self.vehicle_comm,
            alert_manager=self.alert_manager,
            report_interval=state_config.get('report_interval', 60),
            hardware_monitor_interval=state_config.get('hardware_monitor_interval', 10),
            config=self.config.get('alert', {})
        )
        
        task_config = self.config.get('task', {})
        self.task_engine = TaskEngine(
            vehicle_comm=self.vehicle_comm,
            server_client=self.server_client,
            state_manager=self.state_manager,
            logger=self.logger,
            audit_logger=self.audit_logger,
            config=task_config
        )
        
        heartbeat_config = self.config.get('heartbeat', {})
        self.heartbeat_manager = HeartbeatManager(
            server_client=self.server_client,
            interval=heartbeat_config.get('interval', 30),
            timeout_count=heartbeat_config.get('timeout_count', 3)
        )
        
        self.heartbeat_manager.on_heartbeat_timeout(self._on_heartbeat_timeout)
        
        self.logger.info("All modules initialized successfully")
    
    async def _on_heartbeat_timeout(self) -> None:
        """心跳超时回调"""
        self.logger.warn("Heartbeat timeout, attempting to reconnect...")
        
        if self.alert_manager:
            await self.alert_manager.report_communication_error(
                source='heartbeat',
                message='Heartbeat timeout, connection lost'
            )
        
        if self.server_client:
            success = await self.server_client.reconnect()
            if success:
                self.logger.info("Reconnected to server")
            else:
                self.logger.error("Failed to reconnect to server")
    
    async def start(self) -> None:
        """启动所有模块"""
        if self._is_running:
            return
        
        self._is_running = True
        
        await self.heartbeat_manager.start()
        self.logger.info("Heartbeat manager started")
        
        await self.state_manager.start()
        self.logger.info("State manager started")
        
        await self.task_engine.start()
        self.logger.info("Task engine started")
        
        self.logger.info("Vehicle diagnostic agent started successfully")
        
        await self._task_receive_loop()
    
    async def _task_receive_loop(self) -> None:
        """任务接收循环"""
        while self._is_running:
            try:
                task = await self.server_client.receive_task()
                
                if task:
                    task_id = task.get('task_id')
                    self.logger.info(f"Received task: {task_id}")
                    
                    try:
                        await self.task_engine.submit_task(task)
                    except Exception as e:
                        self.logger.error(f"Failed to submit task {task_id}: {e}")
                
                await asyncio.sleep(0.1)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Task receive loop error: {e}")
                await asyncio.sleep(1)
    
    async def stop(self) -> None:
        """停止所有模块"""
        if not self._is_running:
            return
        
        self._is_running = False
        
        self.logger.info("Stopping vehicle diagnostic agent...")
        
        if self.task_engine:
            await self.task_engine.stop()
        
        if self.state_manager:
            await self.state_manager.stop()
        
        if self.heartbeat_manager:
            await self.heartbeat_manager.stop()
        
        if self.vehicle_comm:
            await self.vehicle_comm.shutdown()
        
        if self.server_client:
            await self.server_client.disconnect()
        
        self.logger.info("Vehicle diagnostic agent stopped")
    
    async def run(self) -> None:
        """运行主循环"""
        try:
            await self.initialize()
            await self.start()
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.exception(f"Fatal error: {e}")
        finally:
            await self.stop()


async def main() -> None:
    """主函数"""
    config_file = './config/device.yaml'
    
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    
    agent = VehicleDiagAgent(config_file)
    
    loop = asyncio.get_event_loop()
    
    def signal_handler():
        asyncio.create_task(agent.stop())
    
    try:
        loop.add_signal_handler(signal.SIGINT, signal_handler)
        loop.add_signal_handler(signal.SIGTERM, signal_handler)
    except NotImplementedError:
        pass
    
    await agent.run()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
