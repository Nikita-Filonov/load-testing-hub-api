from types import SimpleNamespace

from apps.compares.controllers.compare_settings import (
    get_or_create_compare_settings,
    update_compare_settings,
)
from apps.compares.schema.compare_settings import UpdateCompareSettingsRequest
from services.comparisons.settings import ComparisonSettingsService


async def test_compare_settings_read_and_partial_update(
    compare_settings_repository: SimpleNamespace,
) -> None:
    service = ComparisonSettingsService(compare_settings_repository)
    current = await get_or_create_compare_settings(7, service)
    changed = await update_compare_settings(
        7,
        UpdateCompareSettingsRequest(
            highlightThreshold=current.settings.highlight_threshold
        ),
        service,
    )

    compare_settings_repository.get_or_create.assert_awaited_once_with(7)
    update = compare_settings_repository.update.await_args
    assert update.args[0] == 7
    assert list(update.args[1]) == ["highlight_threshold"]
    assert changed.settings.service_id == 7
