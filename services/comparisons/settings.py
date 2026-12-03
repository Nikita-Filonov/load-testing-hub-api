from infrastructure.postgres.models import CompareSettingsModel
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)


class ComparisonSettingsService:
    def __init__(self, settings: CompareSettingsRepository):
        self._settings = settings

    async def get(self, service_id: int) -> CompareSettingsModel:
        return await self._settings.get_or_create(service_id=service_id)

    async def update(self, service_id: int, fields: dict) -> CompareSettingsModel:
        return await self._settings.update(service_id=service_id, data=fields)
