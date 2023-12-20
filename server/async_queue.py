import asyncio

class AsyncQueue:
    def __init__(self):
        self._queue = asyncio.Queue()

    def enqueue_async_task(self, task):
        self._queue.put_nowait(task)
    
    def get(self):
        return self._queue.get()
    
    def task_done(self):
        self._queue.task_done()

async_queue = AsyncQueue()