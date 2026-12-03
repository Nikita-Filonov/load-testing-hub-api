from core.results.ratios import NewRatioResult
from infrastructure.postgres.models import RatioResultsModel
from infrastructure.postgres.repositories.ratio_results import RatioResultsRepository


class RatioResultsService:
    def __init__(self, results: RatioResultsRepository):
        self._results = results

    async def get(self, load_test_result_id: int) -> RatioResultsModel | None:
        return await self._results.get_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )

    async def create(self, fields: NewRatioResult) -> None:
        await self._results.create(data=fields)
