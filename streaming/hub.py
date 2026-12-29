import asyncio


class SnapshotHub:

    def __init__(self):
        self.clients = set()
        self.has_clients = asyncio.Event()
        self.failed = False

    def subscribe(self):
        queue = asyncio.Queue(maxsize=1)

        self.clients.add(queue)
        self.has_clients.set()

        if self.failed:
            queue.put_nowait(None)

        return queue

    def unsubscribe(self, queue):
        self.clients.discard(queue)

        if not self.clients:
            self.has_clients.clear()

    def broadcast(self, snapshot):
        for queue in self.clients:

            if queue.full():
                queue.get_nowait()
                queue.task_done()

            queue.put_nowait(snapshot)

    def fail(self):
        self.failed = True
        self.broadcast(None)