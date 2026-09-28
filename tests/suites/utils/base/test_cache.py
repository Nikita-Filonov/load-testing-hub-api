from tests.fixtures.cache import FakeClock
from utils.base.cache import CacheStore


def test_cache_returns_value_while_fresh(cache_clock: FakeClock) -> None:
    store = CacheStore()
    key = ("get_data", frozenset({("key", 1)}))
    store.set_value(key, "value")

    cache_clock.advance(5)
    assert store.is_cached(key)
    assert store.get_cached_result(key, lifetime=10) == "value"


def test_cache_discards_expired_value(cache_clock: FakeClock) -> None:
    store = CacheStore()
    key = ("get_data", frozenset())
    store.set_value(key, "value")

    cache_clock.advance(11)
    assert store.get_cached_result(key, lifetime=10) is None
    assert not store.is_cached(key)
