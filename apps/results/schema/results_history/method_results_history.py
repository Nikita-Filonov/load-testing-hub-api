from pydantic import Field

from apps.results.schema.results_history.base import CreateResultsHistoryRequest
from apps.shared.schema.query import QuerySchema


class GetMethodResultsHistoryQuery(QuerySchema):
    method_result_id: int = Field(alias="methodResultId")


class CreateMethodResultsHistoryRequest(CreateResultsHistoryRequest):
    method_result_id: int = Field(alias="methodResultId")
