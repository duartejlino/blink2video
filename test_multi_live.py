import contextlib
import threading
import unittest

from multi_live import MultiLiveGate


class MultiLiveGateTests(unittest.TestCase):
    def setUp(self):
        self.slot = threading.BoundedSemaphore(1)
        self.events = []

        @contextlib.contextmanager
        def hub():
            self.events.append("hub acquired")
            try:
                yield
            finally:
                self.events.append("hub released")

        self.gate = MultiLiveGate(
            self.slot, hub,
            lambda: self.events.append("first"),
            lambda: self.events.append("last"),
        )

    def test_two_distinct_networks_and_independent_release(self):
        self.assertTrue(self.gate.acquire("a", "network1"))
        self.assertTrue(self.gate.acquire("b", "network2"))
        self.assertFalse(self.gate.acquire("c", "network3"))
        self.assertFalse(self.slot.acquire(blocking=False))
        self.assertTrue(self.gate.release("a"))
        self.assertFalse(self.gate.release("a"))
        self.assertFalse(self.slot.acquire(blocking=False))
        self.assertEqual(self.events, ["hub acquired", "first"])
        self.assertTrue(self.gate.release("b"))
        self.assertTrue(self.slot.acquire(blocking=False))
        self.slot.release()
        self.assertEqual(self.events, ["hub acquired", "first",
                                       "hub released", "last"])

    def test_duplicate_network_and_invalid_identity(self):
        self.assertFalse(self.gate.acquire("a", ""))
        self.assertTrue(self.gate.acquire("a", "network1"))
        self.assertFalse(self.gate.acquire("b", "network1"))
        self.assertFalse(self.gate.acquire("a", "network2"))
        self.assertTrue(self.gate.release("a"))

    def test_ordinary_operation_is_exclusive(self):
        self.assertTrue(self.slot.acquire(blocking=False))
        self.assertFalse(self.gate.acquire("a", "network1"))
        self.assertEqual(self.events, [])
        self.slot.release()
        self.assertTrue(self.gate.acquire("a", "network1"))
        self.gate.release("a")

    def test_failed_hub_acquisition_releases_slot(self):
        @contextlib.contextmanager
        def broken_hub():
            raise RuntimeError("busy")
            yield

        gate = MultiLiveGate(self.slot, broken_hub)
        with self.assertRaises(RuntimeError):
            gate.acquire("a", "network1")
        self.assertTrue(self.slot.acquire(blocking=False))
        self.slot.release()

    def test_concurrent_admission_never_exceeds_two(self):
        barrier = threading.Barrier(6)
        results = []
        result_lock = threading.Lock()

        def attempt(i):
            barrier.wait()
            admitted = self.gate.acquire(str(i), str(i))
            with result_lock:
                results.append((i, admitted))

        threads = [threading.Thread(target=attempt, args=(i,))
                   for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sum(admitted for _, admitted in results), 2)
        for i, admitted in results:
            if admitted:
                self.gate.release(str(i))
        self.assertEqual(self.events.count("hub acquired"), 1)
        self.assertEqual(self.events.count("hub released"), 1)


if __name__ == "__main__":
    unittest.main()
