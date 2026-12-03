from typing import Annotated

from fastapi import Depends

from infrastructure.postgres.dependencies import (
    LoadTestResultsRepositoryDependency,
    MethodResultsRepositoryDependency,
)
from services.analytics.methods import MethodAnalyticsService
from services.analytics.results import RunAnalyticsService


def get_run_analytics_service(
    results: LoadTestResultsRepositoryDependency,
) -> RunAnalyticsService:
    return RunAnalyticsService(results=results)


def get_method_analytics_service(
    results: MethodResultsRepositoryDependency,
) -> MethodAnalyticsService:
    return MethodAnalyticsService(results=results)


RunAnalyticsServiceDependency = Annotated[
    RunAnalyticsService, Depends(get_run_analytics_service)
]
MethodAnalyticsServiceDependency = Annotated[
    MethodAnalyticsService, Depends(get_method_analytics_service)
]
