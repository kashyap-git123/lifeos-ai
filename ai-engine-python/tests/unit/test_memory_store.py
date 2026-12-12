from unittest.mock import patch
from lifeos_ai.services.memory_store import MemoryStore


def test_memory_store_queries_are_owner_scoped():
    with patch("lifeos_ai.services.memory_store.connection") as connect:
        cursor = connect.return_value.__enter__.return_value
        cursor.execute.return_value.fetchone.return_value = {"id": 10}
        store = MemoryStore()
        assert store.conversation_exists(42, 10)
        args = cursor.execute.call_args.args
        assert args[1] == (10, 42)
