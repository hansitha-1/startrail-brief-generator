"""In-memory storage for generated mission briefs."""

from collections import deque
from threading import Lock

DEFAULT_LIMIT = 5


class BriefStore:
    """Keeps only the most recent briefs, in memory.

    Data is lost when the server restarts. That is acceptable here because
    the assignment asks for a simple in-memory structure, not a database.
    """

    def __init__(self, limit: int = DEFAULT_LIMIT):
        # A deque with maxlen drops the oldest item automatically when a
        # new one is added, so memory use can never grow without bound.
        self._briefs = deque(maxlen=limit)
        # The server can handle several requests at the same time, so a
        # lock stops two of them from changing the deque at once.
        self._lock = Lock()

    def add(self, brief: str) -> None:
        with self._lock:
            self._briefs.append(brief)

    def last(self) -> list[str]:
        """Return the stored briefs, newest first."""
        with self._lock:
            return list(reversed(self._briefs))

    def clear(self) -> None:
        with self._lock:
            self._briefs.clear()