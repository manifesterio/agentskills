import os
import tempfile
import unittest

from tinyqueue.store import FileStore, MemoryStore


class StoreTests(unittest.TestCase):
    def test_a_file_store_returns_its_events_in_order(self):
        with tempfile.TemporaryDirectory() as folder:
            store = FileStore(os.path.join(folder, "log"))
            store.append({"op": "put", "id": 1, "payload": "a"})
            store.append({"op": "take", "id": 1})
            self.assertEqual([e["op"] for e in store.events()], ["put", "take"])

    def test_a_new_file_store_is_empty(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(FileStore(os.path.join(folder, "log")).events(), [])

    def test_a_memory_store_hands_out_copies(self):
        store = MemoryStore()
        store.append({"op": "put", "id": 1, "payload": "a"})
        store.events()[0]["op"] = "changed"
        self.assertEqual(store.events()[0]["op"], "put")


if __name__ == "__main__":
    unittest.main()
