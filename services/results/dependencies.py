from typing import Annotated

from fastapi import Depends

from infrastructure.postgres.dependencies import (
    CompareSettingsRepositoryDependency,
    ExceptionResultsRepositoryDependency,
    LoadTestResultsHistoryRepositoryDependency,
    LoadTestResultsRepositoryDependency,
    MethodResultsHistoryRepositoryDependency,
    MethodResultsRepositoryDependency,
    RatioResultsRepositoryDependency,
)
from services.results.exceptions import ExceptionResultsService
from services.results.history import ResultsHistoryService
from services.results.methods import MethodResultsService
from services.results.ratios import RatioResultsService
from services.results.runs import RunResultsService


def get_run_results_service(
    load_test_results: LoadTestResultsRepositoryDependency,
    method_results: MethodResultsRepositoryDependency,
    compare_settings: CompareSettingsRepositoryDependency,
) -> RunResultsService:
    return RunResultsService(
        results=load_test_results,
        method_results=method_results,
        compare_settings=compare_settings,
    )


def get_method_results_service(
    method_results: MethodResultsRepositoryDependency,
    compare_settings: CompareSettingsRepositoryDependency,
) -> MethodResultsService:
    return MethodResultsService(
        results=method_results, compare_settings=compare_settings
    )


def get_results_history_service(
    load_test_results_history: LoadTestResultsHistoryRepositoryDependency,
    method_results_history: MethodResultsHistoryRepositoryDependency,
) -> ResultsHistoryService:
    return ResultsHistoryService(
        runs=load_test_results_history, methods=method_results_history
    )


def get_exception_results_service(
    exception_results: ExceptionResultsRepositoryDependency,
) -> ExceptionResultsService:
    return ExceptionResultsService(results=exception_results)


def get_ratio_results_service(
    ratio_results: RatioResultsRepositoryDependency,
) -> RatioResultsService:
    return RatioResultsService(results=ratio_results)


RunResultsServiceDependency = Annotated[
    RunResultsService, Depends(get_run_results_service)
]
MethodResultsServiceDependency = Annotated[
    MethodResultsService, Depends(get_method_results_service)
]
ResultsHistoryServiceDependency = Annotated[
    ResultsHistoryService, Depends(get_results_history_service)
]
ExceptionResultsServiceDependency = Annotated[
    ExceptionResultsService, Depends(get_exception_results_service)
]
RatioResultsServiceDependency = Annotated[
    RatioResultsService, Depends(get_ratio_results_service)
]
