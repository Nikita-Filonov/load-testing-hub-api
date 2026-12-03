from tools.base.strings import snake_case_to_pascal_case


def test_pascal_case_preserves_existing_single_word_names() -> None:
    assert snake_case_to_pascal_case("getURL") == "getURL"
    assert snake_case_to_pascal_case("load_test_result") == "LoadTestResult"
