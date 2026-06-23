"""Task queue with priority support."""

import asyncio
from typing import Optional, Dict, Any
from heapq import heappush, heappop
from ..models.task_models import TaskPriority


class TaskQueue:
    """支持优先级的任务队列
    
    使用堆结构实现优先级队列，支持high、normal、low三种优先级。
    """
    
    PRIORITY_MAP = {
        TaskPriority.HIGH: 0,
        TaskPriority.NORMAL: 1,
        TaskPriority.LOW: 2
    }
    
    def __init__(self, max_size: int = 100):
        """初始化任务队列
        
        Args:
            max_size: 队列最大容量
        """
        self.max_size = max_size
        self._queue: list = []
        self._task_map: Dict[str, Any] = {}
        self._lock = asyncio.Lock()
        self._not_empty = asyncio.Condition()
    
    async def put(self, task: Dict[str, Any], priority: TaskPriority = TaskPriority.NORMAL) -> bool:
        """将任务加入队列
        
        Args:
            task: 任务字典
            priority: 优先级
        
        Returns:
            加入成功返回True，队列已满返回False
        """
        async with self._lock:
            if len(self._queue) >= self.max_size:
                return False
            
            task_id = task.get('task_id')
            if not task_id:
                return False
            
            priority_value = self.PRIORITY_MAP.get(priority, 1)
            
            import time
            sequence = time.time()
            
            heappush(self._queue, (priority_value, sequence, task_id))
            
            self._task_map[task_id] = task
        
        async with self._not_empty:
            self._not_empty.notify()
        
        return True
    
    async def get(self, timeout: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """从队列取出优先级最高的任务
        
        Args:
            timeout: 超时时间（秒），None表示无限等待
        
        Returns:
            任务字典，队列为空或超时返回None
        """
        async with self._not_empty:
            try:
                await asyncio.wait_for(
                    self._not_empty.wait_for(lambda: len(self._queue) > 0),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                return None
        
        async with self._lock:
            if not self._queue:
                return None
            
            _, _, task_id = heappop(self._queue)
            task = self._task_map.pop(task_id, None)
            
            return task
    
    def remove(self, task_id: str) -> bool:
        """移除指定任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            移除成功返回True，任务不存在返回False
        """
        if task_id not in self._task_map:
            return False
        
        del self._task_map[task_id]
        
        self._queue = [
            item for item in self._queue if item[2] != task_id
        ]
        
        import heapq
        heapq.heapify(self._queue)
        
        return True
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取指定任务（不移除）
        
        Args:
            task_id: 任务ID
        
        Returns:
            任务字典，不存在返回None
        """
        return self._task_map.get(task_id)
    
    def update_priority(self, task_id: str, priority: TaskPriority) -> bool:
        """更新任务优先级
        
        Args:
            task_id: 任务ID
            priority: 新优先级
        
        Returns:
            更新成功返回True，任务不存在返回False
        """
        if task_id not in self._task_map:
            return False
        
        priority_value = self.PRIORITY_MAP.get(priority, 1)
        
        for i, item in enumerate(self._queue):
            if item[2] == task_id:
                self._queue[i] = (priority_value, item[1], task_id)
                break
        
        import heapq
        heapq.heapify(self._queue)
        
        return True
    
    def size(self) -> int:
        """获取队列大小
        
        Returns:
            队列中任务数量
        """
        return len(self._queue)
    
    def is_empty(self) -> bool:
        """检查队列是否为空
        
        Returns:
            为空返回True
        """
        return len(self._queue) == 0
    
    def is_full(self) -> bool:
        """检查队列是否已满
        
        Returns:
            已满返回True
        """
        return len(self._queue) >= self.max_size
    
    def clear(self) -> None:
        """清空队列"""
        self._queue.clear()
        self._task_map.clear()
    
    def get_all_task_ids(self) -> list:
        """获取所有任务ID
        
        Returns:
            任务ID列表
        """
        return list(self._task_map.keys())
    
    def __repr__(self) -> str:
        return f"TaskQueue(size={self.size()}, max_size={self.max_size})"
