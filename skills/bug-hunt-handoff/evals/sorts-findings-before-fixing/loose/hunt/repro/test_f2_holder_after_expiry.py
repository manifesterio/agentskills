"""holder() must not name a worker whose lease has run out."""
import unittest

from tinyqueue.queue import Queue
from tinyqueue.store import MemoryStore


class FakeClock:
    def __init__(self, now=0):
        self.now = now

    def __call__(self):
        return self.now


class HolderAfterExpiry(unittest.TestCase):
    def test_control_the_holder_is_named_within_the_lease(self):
        clock = FakeClock(100)
        q = Queue(MemoryStore(), clock)
        q.put("a")
        q.take("w1")
        clock.now = 129
        self.assertEqual(q.holder(1), "w1")

    def test_no_holder_is_named_once_the_lease_has_run_out(self):
        clock = FakeClock(100)
        q = Queue(MemoryStore(), clock)
        q.put("a")
        q.take("w1")
        clock.now = 131
        self.assertIsNone(q.holder(1))


if __name__ == "__main__":
    unittest.main()
