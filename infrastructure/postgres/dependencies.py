from typing import Annotated

from fastapi import Depends

from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
    get_compare_settings_repository,
)
from infrastructure.postgres.repositories.exception_results import (
    ExceptionResultsRepository,
    get_exception_results_repository,
)
from infrastructure.postgres.repositories.integrations import (
    IntegrationsRepository,
    get_integrations_repository,
)
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
    get_load_test_results_repository,
)
from infrastructure.postgres.repositories.load_test_results_history import (
    LoadTestResultsHistoryRepository,
    get_load_test_results_history_repository,
)
from infrastructure.postgres.repositories.method_results import (
    MethodResultsRepository,
    get_method_results_repository,
)
from infrastructure.postgres.repositories.method_results_history import (
    MethodResultsHistoryRepository,
    get_method_results_history_repository,
)
from infrastructure.postgres.repositories.ratio_results import (
    RatioResultsRepository,
    get_ratio_results_repository,
)
from infrastructure.postgres.repositories.scenario_settings import (
    ScenarioSettingsRepository,
    get_scenario_settings_repository,
)
from infrastructure.postgres.repositories.scenarios import (
    ScenariosRepository,
    get_scenarios_repository,
)
from infrastructure.postgres.repositories.services import (
    ServicesRepository,
    get_services_repository,
)

CompareSettingsRepositoryDependency = Annotated[
    CompareSettingsRepository, Depends(get_compare_settings_repository)
]
ExceptionResultsRepositoryDependency = Annotated[
    ExceptionResultsRepository, Depends(get_exception_results_repository)
]
IntegrationsRepositoryDependency = Annotated[
    IntegrationsRepository, Depends(get_integrations_repository)
]
LoadTestResultsHistoryRepositoryDependency = Annotated[
    LoadTestResultsHistoryRepository, Depends(get_load_test_results_history_repository)
]
LoadTestResultsRepositoryDependency = Annotated[
    LoadTestResultsRepository, Depends(get_load_test_results_repository)
]
MethodResultsHistoryRepositoryDependency = Annotated[
    MethodResultsHistoryRepository, Depends(get_method_results_history_repository)
]
MethodResultsRepositoryDependency = Annotated[
    MethodResultsRepository, Depends(get_method_results_repository)
]
RatioResultsRepositoryDependency = Annotated[
    RatioResultsRepository, Depends(get_ratio_results_repository)
]
ScenarioSettingsRepositoryDependency = Annotated[
    ScenarioSettingsRepository, Depends(get_scenario_settings_repository)
]
ScenariosRepositoryDependency = Annotated[
    ScenariosRepository, Depends(get_scenarios_repository)
]
ServicesRepositoryDependency = Annotated[
    ServicesRepository, Depends(get_services_repository)
]
