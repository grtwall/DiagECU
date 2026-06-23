"""车辆诊断代理启动脚本 - 使用虚拟CAN演示"""

import asyncio
import sys
import os
import signal
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.config_manager import ConfigManager
from src.logging.logger import Logger, setup_logging
from src.logging.audit_logger import AuditLogger
from src.vehicle.can_connection import CANConnection
from src.models.task_models import TaskCommand, TaskType, TaskPriority, ECUInfo, CommunicationType


class VehicleDiagDemo:
    """车辆诊断代理演示类"""
    
    def __init__(self, config_file: str = '.\\vehicle_diag_agent\\config\\device.yaml'):
        self.config_manager = ConfigManager(config_file)
        self.config = self.config_manager.load()
        
        self.logger = Logger(
            name='vehicle_diag_demo',
            level=self.config.get('logging', {}).get('level', 'INFO'),
            log_dir=self.config.get('logging', {}).get('log_dir', './logs')
        )
        
        self.audit_logger = AuditLogger(
            log_dir=self.config.get('logging', {}).get('log_dir', './logs') + '/audit'
        )
        
        self.can_conn = None
        self._is_running = False
    
    async def initialize(self) -> bool:
        """初始化诊断代理"""
        self.logger.info("=" * 60)
        self.logger.info("车辆诊断代理启动中...")
        self.logger.info("=" * 60)
        
        can_config = self.config.get('can', {})
        
        self.can_conn = CANConnection(
            interface=can_config.get('channel', 'test_channel'),
            bustype=can_config.get('interface', 'virtual'),
            request_id=can_config.get('request_id', 0x7E0),
            response_id=can_config.get('response_id', 0x7E8)
        )
        
        try:
            self.logger.info("正在打开CAN总线...")
            self.can_conn.open_bus()
            self.logger.info("✓ CAN总线已打开")
            
            self.logger.info("正在建立ISO-TP连接...")
            self.can_conn.connect()
            self.logger.info("✓ ISO-TP连接已建立")
            
            self.logger.info("正在创建UDS客户端...")
            uds_client = self.can_conn.get_client()
            self.logger.info(f"✓ UDS客户端已创建: {type(uds_client).__name__}")
            
            self.logger.info("=" * 60)
            self.logger.info("初始化完成")
            self.logger.info("=" * 60)
            
            return True
            
        except Exception as e:
            self.logger.error(f"初始化失败: {e}")
            return False
    
    async def demo_diagnose(self) -> None:
        """演示诊断功能"""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("开始诊断演示")
        self.logger.info("=" * 60)
        
        client = self.can_conn.get_client()
        
        try:
            self.logger.info("\n1. 读取ECU信息 (DID 0xF187 - 车辆识别码VIN)")
            try:
                vin = await self.can_conn.read_data_by_identifier_first(0xF187)
                self.logger.info(f"   VIN: {vin}")
                self.audit_logger.log_task(
                    task_id='demo-001',
                    action='read_vin',
                    details={'vin': str(vin), 'success': True}
                )
            except Exception as e:
                self.logger.warn(f"   无法读取VIN (模拟环境): {e}")
            
            self.logger.info("\n2. 读取ECU软件版本 (DID 0xF180)")
            try:
                sw_version = await self.can_conn.read_data_by_identifier_first(0xF180)
                self.logger.info(f"   软件版本: {sw_version}")
            except Exception as e:
                self.logger.warn(f"   无法读取软件版本 (模拟环境): {e}")
            
            self.logger.info("\n3. 读取诊断故障码 (DTC)")
            try:
                dtc_response = client.get_dtc_by_status_mask(0xFF)
                self.logger.info(f"   DTC响应: {dtc_response}")
            except Exception as e:
                self.logger.warn(f"   无法读取DTC (模拟环境): {e}")
            
            self.logger.info("\n4. 清除诊断故障码")
            try:
                clear_response = client.clear_dtc(0xFF)
                self.logger.info(f"   清除DTC响应: {clear_response}")
            except Exception as e:
                self.logger.warn(f"   无法清除DTC (模拟环境): {e}")
            
            self.logger.info("\n" + "=" * 60)
            self.logger.info("诊断演示完成")
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"诊断过程出错: {e}")
    
    async def demo_security_access(self) -> None:
        """演示安全访问"""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("安全访问演示")
        self.logger.info("=" * 60)
        
        try:
            self.logger.info("1. 切换到编程会话 (0x03)")
            result = await self.can_conn.change_session(0x03)
            self.logger.info(f"   会话切换结果: {result}")
            
            self.logger.info("2. 请求安全访问 (Level 1)")
            result = await self.can_conn.security_access(level=1)
            self.logger.info(f"   安全访问结果: {result}")
            
            self.audit_logger.log_security(
                event='security_access',
                level='INFO',
                details={'level': 1, 'success': result}
            )
            
        except Exception as e:
            self.logger.error(f"安全访问失败 (模拟环境): {e}")
        
        self.logger.info("=" * 60)
    
    async def run(self) -> None:
        """运行诊断代理"""
        if not await self.initialize():
            return
        
        self._is_running = True
        
        print("\n" + "=" * 60)
        print("车辆诊断代理已启动")
        print("=" * 60)
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"CAN接口: {self.config['can']['interface']}")
        print(f"CAN通道: {self.config['can']['channel']}")
        print(f"请求ID: 0x{self.config['can']['request_id']:03X}")
        print(f"响应ID: 0x{self.config['can']['response_id']:03X}")
        print("=" * 60)
        print("\n按 Ctrl+C 停止...\n")
        
        try:
            await self.demo_diagnose()
            await asyncio.sleep(1)
            await self.demo_security_access()
            
            while self._is_running:
                await asyncio.sleep(1)
                
        except asyncio.CancelledError:
            self.logger.info("收到停止信号")
        finally:
            await self.shutdown()
    
    async def shutdown(self) -> None:
        """关闭诊断代理"""
        self.logger.info("\n正在关闭诊断代理...")
        
        if self.can_conn:
            await self.can_conn.close()
            self.logger.info("✓ CAN连接已关闭")
        
        self.logger.info("诊断代理已停止")


async def main():
    """主函数"""
    demo = VehicleDiagDemo('.\\vehicle_diag_agent\\config\\device.yaml')
    
    loop = asyncio.get_event_loop()
    
    def signal_handler():
        demo._is_running = False
    
    try:
        loop.add_signal_handler(signal.SIGINT, signal_handler)
        loop.add_signal_handler(signal.SIGTERM, signal_handler)
    except NotImplementedError:
        pass
    
    await demo.run()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
