"""Where the queue keeps its events. The log only ever grows."""

import json
import os


class FileStore:
    """An append-only file with one JSON event per line."""

    def __init__(self, path):
        self.path = path

    def append(self, event):
        with open(self.path, "a", encoding="utf-8") as log:
            log.write(json.dumps(event, sort_keys=True) + "\n")
            log.flush()
            os.fsync(log.fileno())

    def events(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, encoding="utf-8") as log:
            return [json.loads(line) for line in log if line.strip()]


class MemoryStore:
    """The same contract in memory, for tests."""

    def __init__(self):
        self._events = []

    def append(self, event):
        self._events.append(dict(event))

    def events(self):
        return [dict(event) for event in self._events]
