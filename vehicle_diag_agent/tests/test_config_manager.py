import pytest
import tempfile
import yaml
from pathlib import Path
from src.config.config_manager import ConfigManager


@pytest.fixture
def temp_config_file():
    config_data = {
        'device': {
            'id': 'test-device-001',
            'name': 'Test Device'
        },
        'server': {
            'url': 'http://localhost',
            'port': 8080
        },
        'can': {
            'interface': 'socketcan',
            'channel': 'vcan0'
        },
        'logging': {
            'level': 'INFO',
            'log_dir': './logs'
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config_data, f)
        temp_path = f.name
    
    yield temp_path
    
    Path(temp_path).unlink(missing_ok=True)


def test_load_config(temp_config_file):
    manager = ConfigManager(temp_config_file)
    config = manager.load()
    
    assert config is not None
    assert config['device']['id'] == 'test-device-001'
    assert config['server']['url'] == 'http://localhost'
    assert config['server']['port'] == 8080


def test_get_value(temp_config_file):
    manager = ConfigManager(temp_config_file)
    manager.load()
    
    assert manager.get('device.id') == 'test-device-001'
    assert manager.get('server.url') == 'http://localhost'
    assert manager.get('nonexistent.key', 'default') == 'default'


def test_set_value(temp_config_file):
    manager = ConfigManager(temp_config_file)
    manager.load()
    
    manager.set('device.name', 'Updated Device')
    assert manager.get('device.name') == 'Updated Device'


def test_reload_config(temp_config_file):
    manager = ConfigManager(temp_config_file)
    config1 = manager.load()
    
    config2 = manager.reload()
    
    assert config2 is not None
    assert config2['device']['id'] == 'test-device-001'
