from typing import Self

from fastapi import Query
from pydantic import Field

from tools.protocols import ProtocolType
from tools.schema.query import QuerySchema


class GetCompareMethodResultsHistoryQuery(QuerySchema):
    method: str
    protocol: ProtocolType | None = None
    load_test_result_id: int = Field(alias="loadTestResultId")
    compare_with_load_test_results: list[int] = Field(
        alias="compareWithLoadTestResults"
    )

    @classmethod
    async def as_query(
        cls,
        method: str = Query(),
        protocol: ProtocolType | None = Query(default=None),
        load_test_result_id: int = Query(alias="loadTestResultId"),
        compare_with_load_test_results: list[int] = Query(
            alias="compareWithLoadTestResults"
        ),
    ) -> Self:
        return GetCompareMethodResultsHistoryQuery(
            method=method,
            protocol=protocol,
            load_test_result_id=load_test_result_id,
            compare_with_load_test_results=compare_with_load_test_results,
        )
