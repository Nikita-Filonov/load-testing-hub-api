from copy import deepcopy
from types import SimpleNamespace

import pytest

from apps.compares.schema.compare import CompareExplanationSummary, MetricName
from apps.compares.schema.compare import (
    LoadTestResultCompare as LoadTestResultCompareSchema,
)
from core.comparisons.compare import (
    BaseCompare,
    BuildBaseCompareParams,
    BuildMethodResultCompare,
    LoadTestResultCompare,
    MethodResultCompare,
)
from core.comparisons.configuration import CompareSettings
from core.comparisons.context import CompareSettingsContext
from core.metrics import MetricKey
from core.protocols import ProtocolType


def score(
    settings: CompareSettings,
    context: CompareSettingsContext = CompareSettingsContext.COMPARE_WITH_AVERAGE,
) -> BaseCompare:
    return LoadTestResultCompare.build(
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
    comparison_settings.weights["requests_per_second"] = 0.25
    comparison_settings.weights["average_response_time"] = 0.75

    comparison = score(comparison_settings)

    assert comparison.requests_per_second.compare == 10
    assert comparison.average_response_time.compare == -50
    assert comparison.compare == -35
    assert CompareExplanationSummary.model_validate(comparison.explanation).model_dump(
        mode="json"
    ) == {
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
    public = LoadTestResultCompareSchema.model_validate(comparison).model_dump(
        by_alias=True
    )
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
        comparison_settings.highlight_threshold[other_context.value] = -21
    comparison_settings.highlight_threshold[context.value] = -20

    comparison = score(settings=comparison_settings, context=context)

    assert comparison.compare == -20
    assert comparison.highlight is True


@pytest.mark.parametrize(("threshold", "highlight"), [(-20.01, False), (-19.99, True)])
def test_highlight_checks_both_sides_of_the_boundary(
    comparison_settings: CompareSettings, threshold: float, highlight: bool
) -> None:
    comparison_settings.highlight_threshold["compare_with_average"] = threshold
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
    zero_weights = {key.value: 0.0 for key in MetricKey}

    comparison_settings.weights = {**zero_weights, "number_of_users": 1}
    run = LoadTestResultCompare.build(
        BuildBaseCompareParams(
            actual_instance=SimpleNamespace(number_of_users=120),
            expected_instance=SimpleNamespace(number_of_users=100),
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=deepcopy(comparison_settings),
        )
    )
    comparison_settings.weights = {**zero_weights, "average_content_length": 1}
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
        MetricKey.NUMBER_OF_USERS
    ]
    assert method.compare == -20
    assert [term.metric for term in method.explanation.explanations] == [
        MetricKey.AVERAGE_CONTENT_LENGTH
    ]


def test_accepted_partial_weights_keep_the_configured_contributions(
    comparison_settings: CompareSettings,
) -> None:
    weights = comparison_settings.weights.copy()
    weights["requests_per_second"] = 0.4
    comparison_settings.weights = weights

    comparison = score(comparison_settings)

    assert comparison.compare == -21
    assert (
        CompareExplanationSummary.model_validate(comparison.explanation).formula
        == "(0.4 ⋅ 10.0%) + (0.5 ⋅ -50.0%) = -21.0%"
    )


def test_no_applicable_weights_produces_a_neutral_score(
    comparison_settings: CompareSettings,
) -> None:
    weights = {key.value: 0.0 for key in MetricKey}
    comparison_settings.weights = {**weights, "average_content_length": 1}

    comparison = score(comparison_settings)

    assert comparison.compare == 0
    assert comparison.explanation.explanations == []
    assert (
        CompareExplanationSummary.model_validate(comparison.explanation).formula
        == "0.0%"
    )
