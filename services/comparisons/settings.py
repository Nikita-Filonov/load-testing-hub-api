from core.comparisons.configuration import CompareSettings
from core.comparisons.fields import CompareSettingsPatch
from infrastructure.postgres.models import CompareSettingsModel
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)


async def load_comparison_settings(
    repository: CompareSettingsRepository, *, service_id: int
) -> CompareSettings:
    record = await repository.get_or_create(service_id=service_id)
    return CompareSettings.from_fields(
        service_id=record.service_id,
        weights=record.weights,
        highlight_threshold=record.highlight_threshold,
    )


class ComparisonSettingsService:
    def __init__(self, settings: CompareSettingsRepository):
        self._settings = settings

    async def get(self, service_id: int) -> CompareSettingsModel:
        return await self._settings.get_or_create(service_id=service_id)

    async def update(
        self, service_id: int, fields: CompareSettingsPatch
    ) -> CompareSettingsModel:
        return await self._settings.update(service_id=service_id, data=fields)
