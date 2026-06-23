"""Simple test runner for virtual CAN testing."""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.config_manager import ConfigManager
from src.logging.logger import Logger
from src.vehicle.can_connection import CANConnection


async def test_virtual_can():
    """Test virtual CAN connection."""
    
    print("=" * 60)
    print("车辆诊断代理 - 虚拟CAN测试")
    print("=" * 60)
    
    config_manager = ConfigManager('.\\vehicle_diag_agent\\config\\device.yaml')
    config = config_manager.load()
    
    logger = Logger(
        name='test_can',
        level='DEBUG',
        log_dir='./logs'
    )
    
    logger.info("加载配置文件成功")
    
    can_config = config.get('can', {})
    
    interface = can_config.get('interface', 'virtual')
    channel = can_config.get('channel', 'test_channel')
    request_id = can_config.get('request_id', 0x7E0)
    response_id = can_config.get('response_id', 0x7E8)
    timeout = can_config.get('timeout', 2.0)
    
    logger.info(f"CAN配置:")
    logger.info(f"  - 接口类型: {interface}")
    logger.info(f"  - 通道: {channel}")
    logger.info(f"  - 请求ID: 0x{request_id:03X}")
    logger.info(f"  - 响应ID: 0x{response_id:03X}")
    logger.info(f"  - 超时: {timeout}秒")
    
    can_conn = CANConnection(
        interface=channel,
        bustype=interface,
        request_id=request_id,
        response_id=response_id
    )
    
    try:
        logger.info("步骤1: 打开CAN总线...")
        can_conn.open_bus()
        logger.info("✓ CAN总线已打开")
        
        logger.info("步骤2: 建立ISO-TP连接...")
        can_conn.connect()
        logger.info("✓ ISO-TP连接已建立")
        
        logger.info("步骤3: 创建UDS客户端...")
        uds_client = can_conn.get_client()
        logger.info(f"✓ UDS客户端已创建: {type(uds_client).__name__}")
        
        logger.info("=" * 60)
        logger.info("测试完成 - CAN连接正常工作")
        logger.info("=" * 60)
        
        print("\n✅ 虚拟CAN连接测试成功!")
        print(f"   - 接口类型: {interface}")
        print(f"   - 通道: {channel}")
        print(f"   - 请求ID: 0x{request_id:03X}")
        print(f"   - 响应ID: 0x{response_id:03X}")
        print(f"   - UDS客户端: {type(uds_client).__name__}")
        
        return True
        
    except Exception as e:
        logger.error(f"测试失败: {e}")
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        logger.info("正在关闭CAN连接...")
        await can_conn.close()
        logger.info("✓ CAN连接已关闭")


if __name__ == '__main__':
    try:
        result = asyncio.run(test_virtual_can())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
