from typing import Annotated

from fastapi import Depends

from infrastructure.postgres.dependencies import (
    IntegrationsRepositoryDependency,
    LoadTestResultsRepositoryDependency,
    MethodResultsRepositoryDependency,
    ScenarioSettingsRepositoryDependency,
    ScenariosRepositoryDependency,
    ServicesRepositoryDependency,
)
from services.catalog.load_test_services import LoadTestServiceCatalog
from services.catalog.scenario_settings import ScenarioSettingsService
from services.catalog.scenarios import ScenarioService


def get_load_test_service_catalog(
    services: ServicesRepositoryDependency,
    scenarios: ScenariosRepositoryDependency,
    integrations: IntegrationsRepositoryDependency,
    method_results: MethodResultsRepositoryDependency,
    load_test_results: LoadTestResultsRepositoryDependency,
) -> LoadTestServiceCatalog:
    return LoadTestServiceCatalog(
        services=services,
        scenarios=scenarios,
        integrations=integrations,
        method_results=method_results,
        load_test_results=load_test_results,
    )


def get_scenario_service(
    scenarios: ScenariosRepositoryDependency,
    settings: ScenarioSettingsRepositoryDependency,
    method_results: MethodResultsRepositoryDependency,
    load_test_results: LoadTestResultsRepositoryDependency,
) -> ScenarioService:
    return ScenarioService(
        scenarios=scenarios,
        settings=settings,
        method_results=method_results,
        load_test_results=load_test_results,
    )


def get_scenario_settings_service(
    settings: ScenarioSettingsRepositoryDependency,
) -> ScenarioSettingsService:
    return ScenarioSettingsService(settings=settings)


LoadTestServiceCatalogDependency = Annotated[
    LoadTestServiceCatalog, Depends(get_load_test_service_catalog)
]
ScenarioServiceDependency = Annotated[ScenarioService, Depends(get_scenario_service)]
ScenarioSettingsServiceDependency = Annotated[
    ScenarioSettingsService, Depends(get_scenario_settings_service)
]
