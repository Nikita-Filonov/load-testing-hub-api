from apps.results.constants.method_results.protocol import ProtocolType
from utils.base.strings import get_short_method, snake_case_to_pascal_case


def test_method_names_follow_protocol() -> None:
    assert get_short_method("/my.Service/Execute", ProtocolType.GRPC) == "Execute"
    assert get_short_method("GET /v1/tests", ProtocolType.HTTP) == "GET /v1/tests"
    assert snake_case_to_pascal_case("load_test_result") == "LoadTestResult"
