from typing import Annotated

from fastapi import Depends

from config import Settings, get_settings
from infrastructure.postgres.dependencies import (
    IntegrationsRepositoryDependency,
    LoadTestResultsRepositoryDependency,
)
from services.integrations.service import IntegrationService
from services.integrations.url_builder import IntegrationURLService


def get_integration_service(
    integrations: IntegrationsRepositoryDependency,
) -> IntegrationService:
    return IntegrationService(integrations=integrations)


def get_integration_url_service(
    settings: Annotated[Settings, Depends(get_settings)],
    integrations: IntegrationsRepositoryDependency,
    load_test_results: LoadTestResultsRepositoryDependency,
) -> IntegrationURLService:
    return IntegrationURLService(
        settings=settings,
        integrations=integrations,
        load_test_results=load_test_results,
    )


IntegrationServiceDependency = Annotated[
    IntegrationService, Depends(get_integration_service)
]
IntegrationURLServiceDependency = Annotated[
    IntegrationURLService, Depends(get_integration_url_service)
]
