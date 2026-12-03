from pydantic import Field

from apps.results.schema.results_history.base import CreateResultsHistoryRequest
from apps.shared.schema.query import QuerySchema


class GetLoadTestResultsHistoryQuery(QuerySchema):
    load_test_result_id: int = Field(alias="loadTestResultId")


class CreateLoadTestResultsHistoryRequest(CreateResultsHistoryRequest):
    load_test_result_id: int = Field(alias="loadTestResultId")
