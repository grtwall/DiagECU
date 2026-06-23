import pytest
from unittest.mock import Mock, AsyncMock
from src.state.state_manager import StateManager
from src.models.state_models import ConnectionState


@pytest.fixture
def mock_dependencies():
    server_client = Mock()
    server_client.send_state_update = AsyncMock()
    
    vehicle_comm = Mock()
    vehicle_comm.get_connection_status = Mock(return_value=ConnectionState.CONNECTED)
    
    alert_manager = Mock()
    
    return server_client, vehicle_comm, alert_manager


@pytest.mark.asyncio
async def test_state_manager_creation(mock_dependencies):
    server_client, vehicle_comm, alert_manager = mock_dependencies
    
    state_manager = StateManager(
        server_client=server_client,
        vehicle_comm=vehicle_comm,
        alert_manager=alert_manager,
        report_interval=60
    )
    
    assert state_manager is not None
    assert state_manager._report_interval == 60


@pytest.mark.asyncio
async def test_state_manager_start_stop(mock_dependencies):
    server_client, vehicle_comm, alert_manager = mock_dependencies
    
    state_manager = StateManager(
        server_client=server_client,
        vehicle_comm=vehicle_comm,
        alert_manager=alert_manager,
        report_interval=60
    )
    
    await state_manager.start()
    
    assert state_manager._is_running == True
    
    await state_manager.stop()
    
    assert state_manager._is_running == False


@pytest.mark.asyncio
async def test_state_manager_update_state(mock_dependencies):
    server_client, vehicle_comm, alert_manager = mock_dependencies
    
    state_manager = StateManager(
        server_client=server_client,
        vehicle_comm=vehicle_comm,
        alert_manager=alert_manager,
        report_interval=60
    )
    
    state_manager.update_state('test_key', 'test_value')
    
    assert state_manager.get_state('test_key') == 'test_value'


@pytest.mark.asyncio
async def test_state_manager_get_all_state(mock_dependencies):
    server_client, vehicle_comm, alert_manager = mock_dependencies
    
    state_manager = StateManager(
        server_client=server_client,
        vehicle_comm=vehicle_comm,
        alert_manager=alert_manager,
        report_interval=60
    )
    
    state_manager.update_state('key1', 'value1')
    state_manager.update_state('key2', 'value2')
    
    all_state = state_manager.get_all_state()
    
    assert 'key1' in all_state
    assert 'key2' in all_state
    assert all_state['key1'] == 'value1'
    assert all_state['key2'] == 'value2'
