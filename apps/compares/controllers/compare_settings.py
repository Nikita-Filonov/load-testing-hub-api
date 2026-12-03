from apps.compares.schema.compare_settings import (
    CompareSettings,
    GetCompareSettingsResponse,
    UpdateCompareSettingsRequest,
)
from services.comparisons.settings import ComparisonSettingsService


async def get_or_create_compare_settings(
    service_id: int, service: ComparisonSettingsService
) -> GetCompareSettingsResponse:
    settings = await service.get(service_id=service_id)

    return GetCompareSettingsResponse(settings=CompareSettings.model_validate(settings))


async def update_compare_settings(
    service_id: int,
    request: UpdateCompareSettingsRequest,
    service: ComparisonSettingsService,
) -> GetCompareSettingsResponse:
    settings = await service.update(
        service_id=service_id, fields=request.model_dump(exclude_unset=True)
    )

    return GetCompareSettingsResponse(settings=CompareSettings.model_validate(settings))
