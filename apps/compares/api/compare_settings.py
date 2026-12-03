from fastapi import APIRouter

from apps.compares.controllers.compare_settings import (
    get_or_create_compare_settings,
    update_compare_settings,
)
from apps.compares.schema.compare_settings import (
    GetCompareSettingsResponse,
    UpdateCompareSettingsRequest,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import ComparisonSettingsServiceDependency

compare_settings_router = APIRouter(
    prefix=APIRoutes.COMPARE_SETTINGS, tags=[APIRoutes.COMPARE_SETTINGS.as_tag()]
)


@compare_settings_router.get("/{service_id}", response_model=GetCompareSettingsResponse)
async def get_compare_settings_view(
    service_id: int,
    service: ComparisonSettingsServiceDependency,
):
    return await get_or_create_compare_settings(service_id=service_id, service=service)


@compare_settings_router.patch(
    "/{service_id}", response_model=GetCompareSettingsResponse
)
async def update_compare_settings_view(
    service_id: int,
    request: UpdateCompareSettingsRequest,
    service: ComparisonSettingsServiceDependency,
):
    return await update_compare_settings(
        service_id=service_id, request=request, service=service
    )
