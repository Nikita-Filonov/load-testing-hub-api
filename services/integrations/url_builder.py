from config import Settings
from infrastructure.postgres.models import IntegrationsModel, LoadTestResultsModel
from infrastructure.postgres.repositories.integrations import IntegrationsRepository
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from services.integrations.system import IntegrationSystemType


def get_kibana_integration_url(
    settings: Settings,
    integration: IntegrationsModel,
    load_test_result: LoadTestResultsModel,
) -> str:
    return integration.get_ready_url(
        base_url=settings.normalized_kibana_url,
        to_time=str(
            load_test_result.finished_at.strftime("%Y-%m-%dT%H:%M:%S") + ".000Z"
        ),
        from_time=str(
            load_test_result.started_at.strftime("%Y-%m-%dT%H:%M:%S") + ".000Z"
        ),
    )


def get_grafana_integration_url(
    settings: Settings,
    integration: IntegrationsModel,
    load_test_result: LoadTestResultsModel,
) -> str:
    return integration.get_ready_url(
        base_url=settings.normalized_grafana_url,
        to_time=str(int(load_test_result.finished_at.timestamp()) * 1000),
        from_time=str(int(load_test_result.started_at.timestamp()) * 1000),
    )


def get_kubernetes_integration_url(
    settings: Settings, integration: IntegrationsModel
) -> str:
    return integration.get_ready_url(base_url=settings.normalized_kubernetes_url)


class IntegrationURLService:
    def __init__(
        self,
        *,
        settings: Settings,
        integrations: IntegrationsRepository,
        load_test_results: LoadTestResultsRepository,
    ):
        self._settings = settings
        self._integrations = integrations
        self._load_test_results = load_test_results

    async def build(
        self,
        integration_id: int,
        load_test_result_id: int,
        system_type: IntegrationSystemType,
    ) -> str:
        integration = await self._integrations.get_by_id(integration_id=integration_id)
        result = await self._load_test_results.get_by_id(
            load_test_result_id=load_test_result_id
        )

        match system_type:
            case IntegrationSystemType.KIBANA:
                return get_kibana_integration_url(
                    settings=self._settings,
                    integration=integration,
                    load_test_result=result,
                )
            case IntegrationSystemType.GRAFANA:
                return get_grafana_integration_url(
                    settings=self._settings,
                    integration=integration,
                    load_test_result=result,
                )
            case IntegrationSystemType.KUBERNETES:
                return get_kubernetes_integration_url(
                    settings=self._settings, integration=integration
                )
            case _:
                raise ValueError(
                    f"Unsupported integration system type: {integration.system_type}"
                )
