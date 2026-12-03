from dataclasses import dataclass

from sqlalchemy.orm import InstrumentedAttribute

from infrastructure.postgres.models.base.number_of_requests import (
    NumberOfRequestsModel,
    NumberOfRequestsModelAverages,
    NumberOfRequestsModelDict,
    get_default_number_of_requests_model_dict,
)
from infrastructure.postgres.models.base.percentiles import (
    PercentilesModel,
    PercentilesModelAverages,
    PercentilesModelDict,
    get_default_percentiles_model_dict,
)
from infrastructure.postgres.models.base.requests_per_second import (
    RequestsPerSecondModel,
    RequestsPerSecondModelAverages,
    RequestsPerSecondModelDict,
    get_default_requests_per_second_model_dict,
)
from infrastructure.postgres.models.base.response_times import (
    ResponseTimesModel,
    ResponseTimesModelAverages,
    ResponseTimesModelDict,
    get_default_response_times_model_dict,
)


AverageColumns = tuple[InstrumentedAttribute[float] | InstrumentedAttribute[int], ...]


class MetricsModelDict(
    PercentilesModelDict,
    ResponseTimesModelDict,
    NumberOfRequestsModelDict,
    RequestsPerSecondModelDict
):
    pass


def get_default_metrics_model_dict() -> MetricsModelDict:
    return MetricsModelDict(
        **get_default_percentiles_model_dict(),
        **get_default_response_times_model_dict(),
        **get_default_number_of_requests_model_dict(),
        **get_default_requests_per_second_model_dict()
    )


@dataclass
class MetricsModelAverages(
    PercentilesModelAverages,
    ResponseTimesModelAverages,
    NumberOfRequestsModelAverages,
    RequestsPerSecondModelAverages
):
    ...


class MetricsModel(
    PercentilesModel,
    ResponseTimesModel,
    NumberOfRequestsModel,
    RequestsPerSecondModel
):
    __abstract__ = True

    @classmethod
    def get_average_allowed_columns(cls) -> AverageColumns:
        return (
            cls.response_time_percentile_50,
            cls.response_time_percentile_60,
            cls.response_time_percentile_70,
            cls.response_time_percentile_80,
            cls.response_time_percentile_90,
            cls.response_time_percentile_95,
            cls.response_time_percentile_99,
            cls.response_time_percentile_100,
            cls.max_response_time,
            cls.min_response_time,
            cls.median_response_time,
            cls.average_response_time,
            cls.number_of_requests,
            cls.number_of_failures,
            cls.requests_per_second,
            cls.failures_per_second,
        )
