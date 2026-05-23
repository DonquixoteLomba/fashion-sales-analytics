import time
from threading import Lock
from typing import Any


class TTLCache:
    """
    Простой потокобезопасный кэш с TTL и счётчиками попаданий/промахов.
    Ключи — любые хэшируемые объекты (tuple рекомендуется).
    """

    def __init__(self, ttl: int = 300, name: str = "cache"):
        self._store: dict[str, tuple[Any, float]] = {}
        self._ttl   = ttl
        self._name  = name
        self._lock  = Lock()
        self.hits   = 0
        self.misses = 0

    def get(self, key: tuple) -> Any | None:
        k = repr(key)
        with self._lock:
            entry = self._store.get(k)
            if entry is None:
                self.misses += 1
                return None
            value, ts = entry
            if time.monotonic() - ts > self._ttl:
                del self._store[k]
                self.misses += 1
                return None
            self.hits += 1
            return value

    def set(self, key: tuple, value: Any) -> None:
        k = repr(key)
        with self._lock:
            self._store[k] = (value, time.monotonic())

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
            self.hits   = 0
            self.misses = 0

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._store)

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return round(self.hits / total, 3) if total else 0.0

    def stats(self) -> dict:
        return {
            "name":        self._name,
            "hits":        self.hits,
            "misses":      self.misses,
            "size":        self.size,
            "hit_rate":    self.hit_rate,
            "ttl_seconds": self._ttl,
        }


# Единственный экземпляр — импортируется сервисом и роутом
forecast_cache = TTLCache(ttl=300, name="forecast")
