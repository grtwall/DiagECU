#!/usr/bin/env python3
"""CAN Connection使用示例

展示如何正确使用CANConnection进行车辆诊断。
"""

import asyncio
import logging
from src.vehicle import CANConnection
import udsoncan


async def main():
    """主函数"""
    
    # 1. 创建CAN连接
    can_conn = CANConnection(
        interface='can0',
        bitrate=500000,
        request_id=0x7E0,
        response_id=0x7E8,
        bustype='socketcan'
    )
    
    try:
        # 2. 打开连接
        await can_conn.open()
        print("✓ CAN连接已打开")
        
        # 3. 获取客户端
        client = can_conn.get_client()
        print(f"✓ UDS客户端已创建: txid={hex(client.connection.txid)}, rxid={hex(client.connection.rxid)}")
        
        # 4. 切换到扩展诊断会话
        await can_conn.change_session(
            udsoncan.services.DiagnosticSessionControl.Session.extendedDiagnosticSession
        )
        print("✓ 已切换到扩展诊断会话")
        
        # 5. 读取ECU信息
        ecu_info = await can_conn.read_ecu_info()
        print(f"✓ ECU信息:")
        for key, value in ecu_info.items():
            print(f"  {key}: {value}")
        
        # 6. 读取单个DID
        vin = await can_conn.read_data_by_identifier_first(0xF190)
        print(f"✓ VIN: {vin}")
        
        # 7. 读取DTC
        dtc_info = await can_conn.read_dtc_information()
        print(f"✓ DTC数量: {dtc_info.get('number_of_dtc')}")
        print(f"  DTC列表: {dtc_info.get('dtc_list')}")
        
        # 8. 清除DTC
        success = await can_conn.clear_diagnostic_information()
        print(f"✓ 清除DTC: {'成功' if success else '失败'}")
        
        # 9. 发送测试器在线
        success = await can_conn.tester_present()
        print(f"✓ 测试器在线: {'成功' if success else '失败'}")
        
    except Exception as e:
        print(f"✗ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 10. 关闭连接
        await can_conn.close()
        print("✓ CAN连接已关闭")


async def flash_example():
    """刷写示例"""
    
    can_conn = CANConnection(
        interface='can0',
        request_id=0x7E0,
        response_id=0x7E8
    )
    
    try:
        await can_conn.open()
        
        # 1. 切换到编程会话
        await can_conn.change_session(
            udsoncan.services.DiagnosticSessionControl.Session.programmingSession
        )
        print("✓ 已切换到编程会话")
        
        # 2. 安全访问
        success = await can_conn.security_access(level=1)
        print(f"✓ 安全访问: {'成功' if success else '失败'}")
        
        # 3. 请求下载
        address = 0x08000000
        size = 10240
        max_block_size = await can_conn.request_download(address, size)
        print(f"✓ 请求下载成功，最大块大小: {max_block_size}")
        
        # 4. 传输数据（示例）
        block_number = 1
        data = b'\x00' * (max_block_size - 2)
        success = await can_conn.transfer_data(block_number, data)
        print(f"✓ 传输数据块 {block_number}: {'成功' if success else '失败'}")
        
        # 5. 传输退出
        success = await can_conn.request_transfer_exit()
        print(f"✓ 传输退出: {'成功' if success else '失败'}")
        
        # 6. 切换回默认会话
        await can_conn.change_session(
            udsoncan.services.DiagnosticSessionControl.Session.defaultSession
        )
        print("✓ 已切换回默认会话")
        
    except Exception as e:
        print(f"✗ 刷写错误: {e}")
    
    finally:
        await can_conn.close()


async def custom_security_algo_example():
    """自定义安全算法示例"""
    
    # 自定义安全算法
    def my_security_algo(seed: bytes, params: dict) -> bytes:
        """自定义安全算法"""
        output_key = bytearray(seed)
        xorkey = bytearray(params.get('xorkey', b'\xAA\xBB\xCC\xDD'))
        for i in range(len(seed)):
            output_key[i] = seed[i] ^ xorkey[i % len(xorkey)]
        return bytes(output_key)
    
    can_conn = CANConnection(
        interface='can0',
        request_id=0x7E0,
        response_id=0x7E8
    )
    
    # 设置自定义安全算法
    can_conn.set_security_algorithm(
        algo=my_security_algo,
        params={'xorkey': b'\xAA\xBB\xCC\xDD'}
    )
    
    try:
        await can_conn.open()
        
        success = await can_conn.security_access(level=1)
        print(f"✓ 自定义安全算法访问: {'成功' if success else '失败'}")
        
    except Exception as e:
        print(f"✗ 错误: {e}")
    
    finally:
        await can_conn.close()


async def custom_did_codec_example():
    """自定义DID编解码器示例"""
    
    import struct
    
    # 自定义编解码器
    class MyCustomCodec(udsoncan.DidCodec):
        def encode(self, val):
            return struct.pack('>H', val)
        
        def decode(self, payload):
            return struct.unpack('>H', payload)[0]
        
        def __len__(self):
            return 2
    
    can_conn = CANConnection(
        interface='can0',
        request_id=0x7E0,
        response_id=0x7E8
    )
    
    # 设置自定义DID编解码器
    can_conn.set_data_identifiers({
        0x1234: MyCustomCodec,
        0x5678: udsoncan.AsciiCodec(20),
        0x9ABC: udsoncan.DidCodec('>HH')
    })
    
    try:
        await can_conn.open()
        
        # 读取自定义DID
        data = await can_conn.read_data_by_identifier([0x1234, 0x5678])
        print(f"✓ 自定义DID数据: {data}")
        
    except Exception as e:
        print(f"✗ 错误: {e}")
    
    finally:
        await can_conn.close()


if __name__ == '__main__':
    print("=== 基本诊断示例 ===")
    asyncio.run(main())
    
    print("\n=== 刷写示例 ===")
    asyncio.run(flash_example())
