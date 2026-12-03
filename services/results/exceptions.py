from collections.abc import Sequence

from core.results.fields import ExceptionResultFields
from infrastructure.postgres.models import ExceptionResultsModel
from infrastructure.postgres.repositories.exception_results import (
    ExceptionResultsRepository,
)


class ExceptionResultsService:
    def __init__(self, results: ExceptionResultsRepository):
        self._results = results

    async def list_for_run(
        self, load_test_result_id: int
    ) -> Sequence[ExceptionResultsModel]:
        return await self._results.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )

    async def get(self, result_id: int) -> ExceptionResultsModel | None:
        return await self._results.get_by_id(exception_result_id=result_id)

    async def create(
        self, load_test_result_id: int, rows: Sequence[ExceptionResultFields]
    ) -> None:
        await self._results.create_multiple(
            data=[{**row, "load_test_result_id": load_test_result_id} for row in rows]
        )
