import pytest

from apps.compares.mappers.compare_settings import map_compare_settings_patch
from apps.compares.schema.compare_settings import UpdateCompareSettingsRequest


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        ({}, {}),
        ({"weights": None}, {"weights": None}),
        ({"highlightThreshold": None}, {"highlight_threshold": None}),
    ],
)
def test_compare_settings_patch_preserves_omitted_and_null_fields(
    payload: dict, expected: dict
) -> None:
    request = UpdateCompareSettingsRequest.model_validate(payload)

    assert map_compare_settings_patch(request) == expected
