# P5
import time
from collections import OrderedDict

class TTLCache:
    def __init__(self, capacity, ttl, clock=time.monotonic):
        if capacity < 1 or ttl <= 0:
            raise ValueError("invalid capacity or ttl")
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._data = OrderedDict()

    def _purge(self, now):
        expired = [k for k, (_, exp) in self._data.items() if now >= exp]
        for key in expired:
            del self._data[key]

    def put(self, key, value):
        now = self.clock()
        self._purge(now)
        self._data[key] = (value, now + self.ttl)
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def get(self, key, default=None):
        self._purge(self.clock())
        if key not in self._data:
            return default
        self._data.move_to_end(key)
        return self._data[key][0]

    def __len__(self):
        self._purge(self.clock())
        return len(self._data)
