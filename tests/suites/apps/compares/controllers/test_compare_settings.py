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
    service = ComparisonSettingsService(settings=compare_settings_repository)
    current = await get_or_create_compare_settings(service_id=7, service=service)
    changed = await update_compare_settings(
        service_id=7,
        request=UpdateCompareSettingsRequest(
            highlightThreshold=current.settings.highlight_threshold
        ),
        service=service,
    )

    compare_settings_repository.get_or_create.assert_awaited_once_with(service_id=7)
    update = compare_settings_repository.update.await_args
    assert update.kwargs["service_id"] == 7
    assert list(update.kwargs["data"]) == ["highlight_threshold"]
    assert changed.settings.service_id == 7
