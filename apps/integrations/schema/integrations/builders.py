from pydantic import Field, HttpUrl

from apps.shared.schema.database import DatabaseSchema
from services.integrations.system import IntegrationSystemType


class BuildIntegrationURLRequest(DatabaseSchema):
    system_type: IntegrationSystemType = Field(alias="systemType")
    integration_id: int = Field(alias="integrationId")
    load_test_result_id: int = Field(alias="loadTestResultId")


class BuildIntegrationURLResponse(DatabaseSchema):
    integration_url: HttpUrl = Field(alias="integrationUrl")
