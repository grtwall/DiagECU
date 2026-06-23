import pytest
from src.task.task_queue import TaskQueue
from src.models.task_models import TaskCommand, TaskType, TaskPriority, TaskStatus, ECUInfo, CommunicationType


@pytest.fixture
def task_queue():
    return TaskQueue()


def make_task_dict(task_id: str, priority: TaskPriority = TaskPriority.NORMAL) -> dict:
    ecu = ECUInfo(name='ECU1', can_id=0x7E0)
    task = TaskCommand(
        task_id=task_id,
        task_type=TaskType.DIAGNOSE,
        target_ecu=ecu,
        communication_type=CommunicationType.CAN,
        priority=priority
    )
    return task.model_dump()


def test_task_queue_creation(task_queue):
    assert task_queue is not None
    assert task_queue.size() == 0


@pytest.mark.asyncio
async def test_task_queue_put(task_queue):
    task = make_task_dict('task-001')
    
    result = await task_queue.put(task)
    
    assert result == True
    assert task_queue.size() == 1


@pytest.mark.asyncio
async def test_task_queue_get(task_queue):
    task = make_task_dict('task-001')
    
    await task_queue.put(task)
    
    dequeued = await task_queue.get()
    
    assert dequeued is not None
    assert dequeued['task_id'] == 'task-001'
    assert task_queue.size() == 0


@pytest.mark.asyncio
async def test_task_queue_priority(task_queue):
    low_task = make_task_dict('task-low', TaskPriority.LOW)
    high_task = make_task_dict('task-high', TaskPriority.HIGH)
    normal_task = make_task_dict('task-normal', TaskPriority.NORMAL)
    
    await task_queue.put(low_task, TaskPriority.LOW)
    await task_queue.put(high_task, TaskPriority.HIGH)
    await task_queue.put(normal_task, TaskPriority.NORMAL)
    
    first = await task_queue.get()
    assert first['task_id'] == 'task-high'
    
    second = await task_queue.get()
    assert second['task_id'] == 'task-normal'
    
    third = await task_queue.get()
    assert third['task_id'] == 'task-low'


def test_task_queue_empty(task_queue):
    assert task_queue.is_empty() == True


@pytest.mark.asyncio
async def test_task_queue_size(task_queue):
    task = make_task_dict('task-001')
    
    await task_queue.put(task)
    
    assert task_queue.size() == 1


@pytest.mark.asyncio
async def test_task_queue_remove(task_queue):
    task1 = make_task_dict('task-001')
    task2 = make_task_dict('task-002')
    
    await task_queue.put(task1)
    await task_queue.put(task2)
    
    removed = task_queue.remove('task-001')
    
    assert removed == True
    assert task_queue.size() == 1
    
    remaining = await task_queue.get()
    assert remaining['task_id'] == 'task-002'


@pytest.mark.asyncio
async def test_task_queue_clear(task_queue):
    task1 = make_task_dict('task-001')
    task2 = make_task_dict('task-002')
    
    await task_queue.put(task1)
    await task_queue.put(task2)
    
    task_queue.clear()
    
    assert task_queue.size() == 0
    assert task_queue.is_empty() == True
