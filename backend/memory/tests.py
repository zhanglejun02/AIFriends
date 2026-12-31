from django.test import SimpleTestCase

from memory.interfaces import MemoryRecord
from memory.stubs import MemoryNotReady, get_memory_store


class MemoryStubTests(SimpleTestCase):
    def test_recall_is_empty(self):
        self.assertEqual(get_memory_store().recall(None, "偏好"), [])

    def test_remember_refuses_to_pretend(self):
        record = MemoryRecord(
            memory_id="m1",
            kind="preference",
            content="喜欢简短回复",
            source="user",
        )
        with self.assertRaises(MemoryNotReady):
            get_memory_store().remember(None, record)
