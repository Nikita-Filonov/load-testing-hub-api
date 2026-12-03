import pytest

from tools.protocols import ProtocolType, short_method_name


@pytest.mark.parametrize(
    ("protocol", "method", "expected"),
    [
        (ProtocolType.GRPC, "/my.Service/Execute", "Execute"),
        (ProtocolType.GRPC, "Execute", "Execute"),
        (ProtocolType.HTTP, "GET /v1/tests", "GET /v1/tests"),
        (ProtocolType.KAFKA, "topic/events", "topic/events"),
        ("custom", "path/to/method", "path/to/method"),
    ],
)
def test_short_method_name(protocol: str, method: str, expected: str) -> None:
    assert short_method_name(method=method, protocol=protocol) == expected
