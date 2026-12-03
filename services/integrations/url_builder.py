from config import Settings
from infrastructure.postgres.repositories.integrations import IntegrationsRepository
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from services.integrations.system import IntegrationSystemType


def format_integration_url(
    template: str,
    *,
    base_url: str,
    from_time: str | None = None,
    to_time: str | None = None,
) -> str:
    return template.format(base_url=base_url, from_time=from_time, to_time=to_time)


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
        if system_type == IntegrationSystemType.KUBERNETES:
            return format_integration_url(
                integration.url_template,
                base_url=self._settings.normalized_kubernetes_url,
            )

        result = await self._load_test_results.get_by_id(
            load_test_result_id=load_test_result_id
        )

        match system_type:
            case IntegrationSystemType.KIBANA:
                return format_integration_url(
                    integration.url_template,
                    base_url=self._settings.normalized_kibana_url,
                    from_time=result.started_at.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                    to_time=result.finished_at.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                )
            case IntegrationSystemType.GRAFANA:
                return format_integration_url(
                    integration.url_template,
                    base_url=self._settings.normalized_grafana_url,
                    from_time=str(int(result.started_at.timestamp()) * 1000),
                    to_time=str(int(result.finished_at.timestamp()) * 1000),
                )
            case _:
                raise ValueError(f"Unsupported integration system type: {system_type}")
