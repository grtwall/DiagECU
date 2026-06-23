import pytest
from datetime import datetime
from src.models.task_models import TaskCommand, TaskType, TaskStatus, TaskPriority, ECUInfo, CommunicationType


def test_task_creation():
    ecu = ECUInfo(name='ECU1', can_id=0x7E0)
    task = TaskCommand(
        task_id='task-001',
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        priority=TaskPriority.NORMAL
    )
    
    assert task.task_id == 'task-001'
    assert task.task_type == TaskType.DIAGNOSE
    assert task.priority == TaskPriority.NORMAL


def test_task_with_service_id():
    ecu = ECUInfo(name='ECU1', can_id=0x7E0)
    task = TaskCommand(
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        service_id='0x22'
    )
    
    assert task.service_id == '0x22'
    assert task.get_service_id_int() == 0x22


def test_device_state():
    from src.models.state_models import HardwareStatus, CommunicationStats, DeviceStatus, OnlineStatus, InterfaceStatus
    
    hw_status = HardwareStatus(
        can_interface=InterfaceStatus.OK,
        ethernet_interface=InterfaceStatus.OK,
        cpu_usage=30.0,
        memory_usage=50.0,
        disk_usage=40.0
    )
    
    comm_stats = CommunicationStats()
    
    state = DeviceStatus(
        device_id='device-001',
        online_status=OnlineStatus.ONLINE,
        hardware_status=hw_status,
        communication_stats=comm_stats,
        uptime=3600
    )
    
    assert state.device_id == 'device-001'
    assert state.online_status == OnlineStatus.ONLINE


def test_device_state_offline():
    from src.models.state_models import HardwareStatus, CommunicationStats, DeviceStatus, OnlineStatus, InterfaceStatus
    
    hw_status = HardwareStatus(
        can_interface=InterfaceStatus.ERROR,
        ethernet_interface=InterfaceStatus.UNAVAILABLE,
        cpu_usage=30.0,
        memory_usage=50.0,
        disk_usage=40.0
    )
    
    comm_stats = CommunicationStats()
    
    state = DeviceStatus(
        device_id='device-001',
        online_status=OnlineStatus.OFFLINE,
        hardware_status=hw_status,
        communication_stats=comm_stats,
        uptime=0
    )
    
    assert state.online_status == OnlineStatus.OFFLINE


def test_alert_creation():
    from src.models.alert_models import AlertEvent, EventType, Severity
    
    alert = AlertEvent(
        event_type=EventType.COMMUNICATION_ERROR,
        severity=Severity.WARNING,
        source='CAN',
        message='Connection timeout'
    )
    
    assert alert.event_type == EventType.COMMUNICATION_ERROR
    assert alert.severity == Severity.WARNING


def test_alert_with_details():
    from src.models.alert_models import AlertEvent, EventType, Severity
    
    alert = AlertEvent(
        event_type=EventType.HARDWARE_FAULT,
        severity=Severity.CRITICAL,
        source='CAN',
        message='CAN bus error',
        details={'error_code': '0x01', 'count': 5}
    )
    
    assert alert.event_type == EventType.HARDWARE_FAULT
    assert alert.severity == Severity.CRITICAL
    assert alert.details is not None
    assert alert.details['error_code'] == '0x01'
