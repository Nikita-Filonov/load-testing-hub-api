from pydantic import BaseModel

from tools.schema.metrics.history import ResultsHistory


class GetResultsHistoryResponse(BaseModel):
    results: list[ResultsHistory]


class CreateResultsHistoryRequest(BaseModel):
    results: list[ResultsHistory]
