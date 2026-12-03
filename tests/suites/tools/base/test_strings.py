from tools.base.strings import get_short_method, snake_case_to_pascal_case
from tools.protocols import ProtocolType


def test_method_names_follow_protocol() -> None:
    assert (
        get_short_method(method="/my.Service/Execute", protocol=ProtocolType.GRPC)
        == "Execute"
    )
    assert (
        get_short_method(method="GET /v1/tests", protocol=ProtocolType.HTTP)
        == "GET /v1/tests"
    )
    assert snake_case_to_pascal_case("load_test_result") == "LoadTestResult"
