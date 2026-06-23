"""车辆诊断代理快速启动测试"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.config_manager import ConfigManager
from src.logging.logger import Logger
from src.vehicle.can_connection import CANConnection


async def quick_start():
    """快速启动测试"""
    
    print("\n" + "=" * 70)
    print("       车辆诊断代理 - 快速启动测试")
    print("=" * 70)
    
    config = ConfigManager('./config/device.yaml').load()
    logger = Logger(name='quick_start', level='INFO', log_dir='./logs')
    
    can_config = config['can']
    print(f"\n📋 配置信息:")
    print(f"   • 接口类型: {can_config['interface']}")
    print(f"   • 通道: {can_config['channel']}")
    print(f"   • 请求ID: 0x{can_config['request_id']:03X}")
    print(f"   • 响应ID: 0x{can_config['response_id']:03X}")
    print(f"   • 日志级别: {config['logging']['level']}")
    
    print(f"\n🔧 初始化步骤:")
    
    try:
        print("   [1/3] 创建CAN连接...", end=' ')
        can_conn = CANConnection(
            interface=can_config['channel'],
            bustype=can_config['interface'],
            request_id=can_config['request_id'],
            response_id=can_config['response_id']
        )
        print("✓")
        
        print("   [2/3] 打开CAN总线...", end=' ')
        can_conn.open_bus()
        print("✓")
        
        print("   [3/3] 建立ISO-TP连接...", end=' ')
        can_conn.connect()
        print("✓")
        
        print("\n" + "=" * 70)
        print("       ✅ 启动成功!")
        print("=" * 70)
        
        uds_client = can_conn.get_client()
        print(f"\n📊 系统状态:")
        print(f"   • CAN总线: 已连接")
        print(f"   • ISO-TP: 已建立")
        print(f"   • UDS客户端: {type(uds_client).__name__}")
        print(f"   • 诊断就绪: 是")
        
        print(f"\n💡 可用功能:")
        print(f"   • 读取数据标识符 (ReadDataByIdentifier)")
        print(f"   • 写入数据标识符 (WriteDataByIdentifier)")
        print(f"   • 读取故障码 (ReadDTC)")
        print(f"   • 清除故障码 (ClearDTC)")
        print(f"   • 安全访问 (SecurityAccess)")
        print(f"   • 会话控制 (SessionControl)")
        print(f"   • 例程控制 (RoutineControl)")
        print(f"   • 软件刷写 (SoftwareFlash)")
        
        logger.info("快速启动测试成功")
        
        await can_conn.close()
        print(f"\n✓ 连接已关闭\n")
        
        return True
        
    except Exception as e:
        print(f"✗")
        print(f"\n❌ 启动失败: {e}\n")
        logger.error(f"启动失败: {e}")
        return False


if __name__ == '__main__':
    result = asyncio.run(quick_start())
    sys.exit(0 if result else 1)
