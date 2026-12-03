import pytest

from apps.results.schema.ratio_results import RatioResult


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("load_test_result", "LoadTestResult"),
        ("CheckoutUser", "CheckoutUser"),
        ("getURL", "getURL"),
    ],
)
def test_task_name_is_stable_after_revalidation(name: str, expected: str) -> None:
    task = RatioResult(name=name, ratio=1, tasks=[])
    assert task.name == expected

    restored = RatioResult.model_validate(task.model_dump(mode="json"))
    assert restored.name == expected
