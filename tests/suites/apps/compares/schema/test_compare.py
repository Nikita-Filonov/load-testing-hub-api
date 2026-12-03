from types import SimpleNamespace

import pytest

from services.comparisons.compare import (
    BaseCompare,
    BuildBaseCompareParams,
    BuildMethodResultCompare,
    LoadTestResultCompare,
    MethodResultCompare,
)
from services.comparisons.configuration import (
    CompareSettings,
    CompareSettingsWeights,
)
from services.comparisons.context import CompareSettingsContext
from tools.protocols import ProtocolType
from tools.schema.metrics.base import MetricName


def score(
    settings: CompareSettings,
    context: CompareSettingsContext = CompareSettingsContext.COMPARE_WITH_AVERAGE,
) -> BaseCompare:
    return BaseCompare.build(
        BuildBaseCompareParams(
            actual_instance=SimpleNamespace(
                requests_per_second=110, average_response_time=150
            ),
            expected_instance=SimpleNamespace(
                requests_per_second=100, average_response_time=100
            ),
            context=context,
            settings=settings,
        )
    )


def test_explanation_uses_nonzero_weights_and_reconstructs_the_score(
    comparison_settings: CompareSettings,
) -> None:
    comparison_settings.weights.requests_per_second = 0.25
    comparison_settings.weights.average_response_time = 0.75

    comparison = score(comparison_settings)

    assert comparison.requests_per_second.compare == 10
    assert comparison.average_response_time.compare == -50
    assert comparison.compare == -35
    assert comparison.explanation.model_dump(mode="json") == {
        "explanations": [
            {
                "metric": MetricName.REQUESTS_PER_SECOND.value,
                "weight": 0.25,
                "compare": 10.0,
            },
            {
                "metric": MetricName.AVERAGE_RESPONSE_TIME.value,
                "weight": 0.75,
                "compare": -50.0,
            },
        ],
        "formula": "(0.25 ⋅ 10.0%) + (0.75 ⋅ -50.0%) = -35.0%",
    }
    public = comparison.model_dump(by_alias=True)
    assert public["compare"] == -35
    assert public["requestsPerSecond"] == {
        "actual": 110,
        "expected": 100,
        "compare": 10,
    }
    assert set(public).isdisjoint({"context", "settings"})


@pytest.mark.parametrize("context", list(CompareSettingsContext))
def test_highlight_uses_the_threshold_for_the_current_context(
    comparison_settings: CompareSettings, context: CompareSettingsContext
) -> None:
    for other_context in CompareSettingsContext:
        setattr(comparison_settings.highlight_threshold, other_context.value, -21)
    setattr(comparison_settings.highlight_threshold, context.value, -20)

    comparison = score(settings=comparison_settings, context=context)

    assert comparison.compare == -20
    assert comparison.highlight is True


@pytest.mark.parametrize(("threshold", "highlight"), [(-20.01, False), (-19.99, True)])
def test_highlight_checks_both_sides_of_the_boundary(
    comparison_settings: CompareSettings, threshold: float, highlight: bool
) -> None:
    comparison_settings.highlight_threshold.compare_with_average = threshold
    assert score(comparison_settings).highlight is highlight


@pytest.mark.parametrize("missing_reference", [True, False])
def test_comparison_is_neutral_when_one_side_has_no_metrics(
    comparison_settings: CompareSettings, missing_reference: bool
) -> None:
    populated = SimpleNamespace(requests_per_second=90, average_response_time=100)
    comparison = BaseCompare.build(
        BuildBaseCompareParams(
            actual_instance=populated if missing_reference else None,
            expected_instance=None if missing_reference else populated,
            context=CompareSettingsContext.COMPARE_WITH_AVERAGE,
            settings=comparison_settings,
        )
    )

    metric = comparison.requests_per_second
    assert (metric.actual, metric.expected) == (
        (90, 0) if missing_reference else (0, 90)
    )
    assert metric.compare == comparison.compare == 0


def test_run_and_method_scores_use_their_own_extra_metric(
    comparison_settings: CompareSettings,
) -> None:
    zero_weights = dict.fromkeys(CompareSettingsWeights.model_fields, 0.0)

    comparison_settings.weights = CompareSettingsWeights.model_validate(
        {**zero_weights, "number_of_users": 1}
    )
    run = LoadTestResultCompare.build(
        BuildBaseCompareParams(
            actual_instance=SimpleNamespace(number_of_users=120),
            expected_instance=SimpleNamespace(number_of_users=100),
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=comparison_settings.model_copy(deep=True),
        )
    )
    comparison_settings.weights = CompareSettingsWeights.model_validate(
        {**zero_weights, "average_content_length": 1}
    )
    method = MethodResultCompare.build(
        BuildMethodResultCompare(
            method="GET /checkout",
            protocol=ProtocolType.HTTP,
            actual_instance=SimpleNamespace(average_content_length=80),
            expected_instance=SimpleNamespace(average_content_length=100),
            context=CompareSettingsContext.COMPARE_METHOD_WITH_SCENARIO,
            settings=comparison_settings,
        )
    )

    assert run.compare == 20
    assert [term.metric for term in run.explanation.explanations] == [
        MetricName.NUMBER_OF_USERS
    ]
    assert method.compare == -20
    assert [term.metric for term in method.explanation.explanations] == [
        MetricName.AVERAGE_CONTENT_LENGTH
    ]


def test_accepted_partial_weights_keep_the_configured_contributions(
    comparison_settings: CompareSettings,
) -> None:
    weights = comparison_settings.weights.model_dump()
    weights["requests_per_second"] = 0.4
    comparison_settings.weights = CompareSettingsWeights.model_validate(weights)

    comparison = score(comparison_settings)

    assert comparison.compare == -21
    assert comparison.explanation.formula == "(0.4 ⋅ 10.0%) + (0.5 ⋅ -50.0%) = -21.0%"


def test_no_applicable_weights_produces_a_neutral_score(
    comparison_settings: CompareSettings,
) -> None:
    weights = dict.fromkeys(CompareSettingsWeights.model_fields, 0.0)
    comparison_settings.weights = CompareSettingsWeights.model_validate(
        {**weights, "number_of_users": 1}
    )

    comparison = score(comparison_settings)

    assert comparison.compare == 0
    assert comparison.explanation.explanations == []
    assert comparison.explanation.formula == "0.0%"
