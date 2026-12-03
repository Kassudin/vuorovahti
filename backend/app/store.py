from contextlib import contextmanager
from copy import deepcopy
from threading import RLock

from .seed import build_seed


class DemoStore:
    """Thread-safe in-memory state for the disposable demo environment."""

    def __init__(self):
        self._lock = RLock()
        self._state = build_seed()

    @contextmanager
    def locked_state(self):
        with self._lock:
            yield self._state

    def snapshot(self):
        with self._lock:
            return deepcopy(self._state)

    def reset(self):
        with self._lock:
            self._state = build_seed()
            return deepcopy(self._state)

