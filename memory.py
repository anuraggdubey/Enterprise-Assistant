import time
from collections import defaultdict
from config import settings

class MemoryStore:
    def __init__(self):
        self._histories: dict[str, list] = defaultdict(list)
        self._last_accessed: dict[str, float] = {}

    def get_history(self, session_id: str) -> list:
        self._touch(session_id)
        self._evict_expired()
        return list(self._histories[session_id])

    def add_turn(
        self,
        session_id: str,
        user_message: str,
        assistant_message: str,
    ) -> None:
        self._touch(session_id)
        max_turns = settings.max_history_turns
        history = self._histories[session_id]

        history.append({"role": "user", "content": user_message})
        history.append({"role": "model", "content": assistant_message})

        if len(history) > max_turns * 2:
            self._histories[session_id] = history[-(max_turns * 2):]

    def turn_count(self, session_id: str) -> int:
        return len(self._histories[session_id]) // 2

    def clear_session(self, session_id: str) -> None:
        self._histories.pop(session_id, None)
        self._last_accessed.pop(session_id, None)

    def _touch(self, session_id: str) -> None:
        self._last_accessed[session_id] = time.time()

    def _evict_expired(self) -> None:
        ttl_seconds = settings.session_ttl_minutes * 60
        now = time.time()
        expired = [
            sid for sid, ts in self._last_accessed.items()
            if (now - ts) > ttl_seconds
        ]
        for sid in expired:
            self._histories.pop(sid, None)
            self._last_accessed.pop(sid, None)
