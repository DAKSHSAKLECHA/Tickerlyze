"""Finite admission, request sharing and finite waits for blocking providers."""
from concurrent.futures import ThreadPoolExecutor, wait
from threading import RLock


class Busy(Exception):
    pass


class WorkPool:
    def __init__(self, workers=8, capacity=16):
        self.executor = ThreadPoolExecutor(max_workers=workers)
        self.capacity = capacity
        self.lock = RLock()
        self.pending = {}

    def submit(self, key, operation):
        with self.lock:
            if key in self.pending:
                return self.pending[key]
            if len(self.pending) >= self.capacity:
                raise Busy('Market data is busy. Please retry shortly.')
            future = self.executor.submit(operation)
            self.pending[key] = future
            def release(done):
                with self.lock:
                    if self.pending.get(key) is done:
                        self.pending.pop(key, None)
            future.add_done_callback(release)
            return future

    def run(self, key, operation, timeout=10):
        return self.submit(key, operation).result(timeout=timeout)

    def batch(self, items, key, operation, unavailable, timeout=10):
        futures = {}
        results = {}
        for item in items:
            try:
                futures[item] = self.submit(key(item), lambda item=item: operation(item))
            except Busy:
                results[item] = unavailable(item)
        done, _ = wait(list(futures.values()), timeout=timeout) if futures else (set(), set())
        for item, future in futures.items():
            try:
                results[item] = future.result() if future in done else unavailable(item)
            except Exception:
                results[item] = unavailable(item)
        return [results[item] for item in items]


# Separate orchestration and provider pools prevent nested-pool deadlocks.
providers = WorkPool()
fanout = WorkPool(workers=8, capacity=40)
