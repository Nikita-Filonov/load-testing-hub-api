from pydantic import HttpUrl

from apps.integrations.schema.integrations.builders import (
    BuildIntegrationURLRequest,
    BuildIntegrationURLResponse,
)
from services.integrations.url_builder import IntegrationURLService


async def build_integration_url(
    request: BuildIntegrationURLRequest,
    service: IntegrationURLService,
) -> BuildIntegrationURLResponse:
    url = await service.build(
        request.integration_id, request.load_test_result_id, request.system_type
    )
    return BuildIntegrationURLResponse(integration_url=HttpUrl(url))
