"""An expired lease must be noticed while other jobs keep the queue busy."""
import unittest

from tinyqueue.queue import Queue
from tinyqueue.store import MemoryStore


class FakeClock:
    def __init__(self, now=0):
        self.now = now

    def __call__(self):
        return self.now


class ExpiryUnderLoad(unittest.TestCase):
    def test_control_an_idle_queue_notices_the_expired_lease(self):
        clock = FakeClock(100)
        q = Queue(MemoryStore(), clock)
        stuck = q.put("stuck")
        q.take("w1")
        clock.now = 300
        q.take("w2")
        self.assertNotEqual(q.holder(stuck), "w1")

    def test_a_busy_queue_notices_the_expired_lease(self):
        clock = FakeClock(100)
        q = Queue(MemoryStore(), clock)
        stuck = q.put("stuck")
        q.take("w1")
        for n in range(40):
            clock.now += 5
            q.put(f"job {n}")
            job_id, _ = q.take("w2")
            q.ack(job_id, "w2")
        self.assertNotEqual(q.holder(stuck), "w1", "200 s after the take, w1 still holds the job")


if __name__ == "__main__":
    unittest.main()
