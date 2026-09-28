from types import SimpleNamespace

from apps.compares.constants.compare_settings.context import CompareSettingsContext
from apps.compares.schema.compare_settings import CompareSettings
from apps.compares.schema.compares.compare import BaseCompare, BuildBaseCompareParams


def test_comparison_uses_metric_directions_weights_and_threshold(
    comparison_settings: CompareSettings,
) -> None:
    comparison = BaseCompare.build(
        BuildBaseCompareParams(
            actual_instance=SimpleNamespace(requests_per_second=120, average_response_time=80),
            expected_instance=SimpleNamespace(requests_per_second=100, average_response_time=100),
            context=CompareSettingsContext.COMPARE_WITH_AVERAGE,
            settings=comparison_settings,
        )
    )

    assert comparison.requests_per_second.compare == 20
    assert comparison.average_response_time.compare == 20
    assert comparison.compare == 20
    assert comparison.highlight is True
    assert len(comparison.explanation.explanations) == 2
    assert comparison.model_dump(by_alias=True)["compare"] == 20
