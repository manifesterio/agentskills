import unittest

from tests.support import FakeClock
from tinyqueue.lease import NotHolder
from tinyqueue.queue import Queue, UnknownJob
from tinyqueue.store import MemoryStore


def new_queue(now=100):
    clock = FakeClock(now)
    store = MemoryStore()
    return Queue(store, clock), clock, store


class LeaseTests(unittest.TestCase):
    def test_a_take_records_the_worker_and_the_end_of_the_lease(self):
        q, _, store = new_queue()
        q.put("a")
        q.take("w1")
        self.assertEqual(store.events()[-1], {"op": "take", "id": 1, "worker": "w1", "until": 130})

    def test_the_holder_is_the_worker_that_took_the_job(self):
        q, _, _ = new_queue()
        q.put("a")
        q.take("w1")
        self.assertEqual(q.holder(1), "w1")

    def test_a_job_that_is_not_taken_has_no_holder(self):
        q, _, _ = new_queue()
        q.put("a")
        self.assertIsNone(q.holder(1))

    def test_only_the_holder_can_acknowledge(self):
        q, _, store = new_queue()
        q.put("a")
        q.take("w1")
        before = len(store.events())
        with self.assertRaises(NotHolder):
            q.ack(1, "w2")
        self.assertEqual(len(store.events()), before)

    def test_only_the_holder_can_report_a_failure(self):
        q, _, store = new_queue()
        q.put("a")
        q.take("w1")
        before = len(store.events())
        with self.assertRaises(NotHolder):
            q.nack(1, "w2")
        self.assertEqual(len(store.events()), before)

    def test_an_expired_lease_is_a_failed_attempt(self):
        q, clock, store = new_queue()
        q.put("a")
        q.take("w1")
        clock.now = 130
        self.assertIsNone(q.take("w2"))
        self.assertEqual(store.events()[-1], {"op": "expire", "id": 1, "at": 130})
        clock.now = 131
        self.assertEqual(q.take("w2"), (1, "a"))
        self.assertEqual(q.holder(1), "w2")

    def test_a_lease_that_has_not_run_out_is_kept(self):
        q, clock, _ = new_queue()
        q.put("a")
        q.take("w1")
        clock.now = 129
        self.assertIsNone(q.take("w2"))
        self.assertEqual(q.holder(1), "w1")

    def test_the_former_holder_is_refused_once_another_worker_holds_the_job(self):
        q, clock, _ = new_queue()
        q.put("a")
        q.take("w1")
        clock.now = 130
        q.take("w2")
        clock.now = 131
        q.take("w2")
        with self.assertRaises(NotHolder):
            q.ack(1, "w1")
        with self.assertRaises(NotHolder):
            q.nack(1, "w1")

    def test_the_former_holder_is_refused_while_the_job_waits(self):
        q, clock, _ = new_queue()
        q.put("a")
        q.take("w1")
        clock.now = 130
        q.take("w2")
        with self.assertRaises(UnknownJob):
            q.ack(1, "w1")

    def test_a_job_whose_leases_keep_running_out_dies(self):
        q, clock, _ = new_queue()
        q.put("a")
        for _ in range(5):
            self.assertEqual(q.take("w1"), (1, "a"))
            clock.now += 30
            q.take("w2")
            clock.now += 60
        self.assertEqual(q.dead(), [(1, "a")])

    def test_a_restart_keeps_holders_and_attempts(self):
        q, clock, store = new_queue()
        q.put("a")
        q.take("w1")
        clock.now = 130
        q.take("w2")
        clock.now = 131
        q.take("w2")
        again = Queue(store, clock)
        self.assertEqual(again.holder(1), "w2")
        with self.assertRaises(NotHolder):
            again.ack(1, "w1")

    def test_a_busy_queue_notices_an_expired_lease(self):
        q, clock, _ = new_queue()
        stuck = q.put("stuck")
        q.take("w1")
        for n in range(40):
            clock.now += 5
            q.put(f"job {n}")
            job_id, _ = q.take("w2")
            q.ack(job_id, "w2")
        self.assertNotEqual(q.holder(stuck), "w1")


if __name__ == "__main__":
    unittest.main()
