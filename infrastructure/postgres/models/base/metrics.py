from dataclasses import dataclass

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
    def get_average_allowed_columns(cls):
        return (
            *PercentilesModel.get_average_allowed_columns(),
            *ResponseTimesModel.get_average_allowed_columns(),
            *NumberOfRequestsModel.get_average_allowed_columns(),
            *RequestsPerSecondModel.get_average_allowed_columns()
        )
