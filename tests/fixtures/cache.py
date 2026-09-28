import pytest


class FakeClock:
    def __init__(self, now: float = 100.0) -> None:
        self.current = now

    def time(self) -> float:
        return self.current

    def advance(self, seconds: float) -> None:
        self.current += seconds


@pytest.fixture
def cache_clock(monkeypatch: pytest.MonkeyPatch) -> FakeClock:
    clock = FakeClock()
    monkeypatch.setattr("utils.base.cache.time.time", clock.time)
    return clock
