import unittest

from tests.support import FakeClock
from tinyqueue.queue import Queue, UnknownJob
from tinyqueue.store import MemoryStore


def new_queue(now=0):
    clock = FakeClock(now)
    store = MemoryStore()
    return Queue(store, clock), clock, store


class BasicTests(unittest.TestCase):
    def test_jobs_come_out_oldest_first(self):
        q, _, _ = new_queue()
        q.put("a")
        q.put("b")
        self.assertEqual(q.take("w1"), (1, "a"))
        self.assertEqual(q.take("w1"), (2, "b"))

    def test_an_empty_queue_hands_out_nothing(self):
        q, _, _ = new_queue()
        self.assertIsNone(q.take("w1"))

    def test_a_taken_job_is_not_handed_out_again(self):
        q, _, _ = new_queue()
        q.put("a")
        q.take("w1")
        self.assertIsNone(q.take("w1"))

    def test_an_acknowledged_job_is_gone(self):
        q, _, _ = new_queue()
        q.put("a")
        q.take("w1")
        q.ack(1, "w1")
        self.assertIsNone(q.take("w1"))

    def test_a_job_that_is_not_taken_cannot_be_acknowledged(self):
        q, _, _ = new_queue()
        q.put("a")
        with self.assertRaises(UnknownJob):
            q.ack(1, "w1")

    def test_a_restart_keeps_what_was_put_and_taken(self):
        q, clock, store = new_queue()
        q.put("a")
        q.put("b")
        q.take("w1")
        again = Queue(store, clock)
        self.assertEqual(again.take("w1"), (2, "b"))


class RetryTests(unittest.TestCase):
    def test_a_failed_job_waits_one_second(self):
        q, clock, _ = new_queue(100)
        q.put("a")
        q.take("w1")
        q.nack(1, "w1")
        self.assertIsNone(q.take("w1"))
        clock.now = 101
        self.assertEqual(q.take("w1"), (1, "a"))

    def test_the_wait_doubles_with_each_failure(self):
        q, clock, _ = new_queue(100)
        q.put("a")
        for wait in (1, 2, 4):
            q.take("w1")
            q.nack(1, "w1")
            clock.now += wait - 1
            self.assertIsNone(q.take("w1"))
            clock.now += 1
        self.assertEqual(q.take("w1"), (1, "a"))

    def test_the_wait_runs_from_the_failure(self):
        q, clock, _ = new_queue(100)
        q.put("a")
        q.take("w1")
        clock.now = 150
        q.nack(1, "w1")
        clock.now = 150
        self.assertIsNone(q.take("w1"))
        clock.now = 151
        self.assertEqual(q.take("w1"), (1, "a"))

    def test_a_job_dies_after_five_attempts(self):
        q, clock, _ = new_queue(100)
        q.put("a")
        for _ in range(5):
            self.assertEqual(q.take("w1"), (1, "a"))
            q.nack(1, "w1")
            clock.now += 60
        self.assertIsNone(q.take("w1"))
        self.assertEqual(q.dead(), [(1, "a")])

    def test_a_job_that_succeeds_is_not_dead(self):
        q, _, _ = new_queue()
        q.put("a")
        q.take("w1")
        q.ack(1, "w1")
        self.assertEqual(q.dead(), [])

    def test_other_jobs_are_handed_out_while_one_waits(self):
        q, _, _ = new_queue(100)
        q.put("a")
        q.put("b")
        q.take("w1")
        q.nack(1, "w1")
        self.assertEqual(q.take("w1"), (2, "b"))

    def test_a_restart_keeps_waits_and_attempts(self):
        q, clock, store = new_queue(100)
        q.put("a")
        q.take("w1")
        q.nack(1, "w1")
        again = Queue(store, clock)
        self.assertIsNone(again.take("w1"))
        clock.now = 101
        self.assertEqual(again.take("w1"), (1, "a"))

    def test_a_restart_keeps_the_dead_list(self):
        q, clock, store = new_queue(100)
        q.put("a")
        for _ in range(5):
            q.take("w1")
            q.nack(1, "w1")
            clock.now += 60
        self.assertEqual(Queue(store, clock).dead(), [(1, "a")])

    def test_a_failure_of_a_job_that_is_not_taken_is_refused(self):
        q, _, _ = new_queue()
        q.put("a")
        with self.assertRaises(UnknownJob):
            q.nack(1, "w1")


if __name__ == "__main__":
    unittest.main()
