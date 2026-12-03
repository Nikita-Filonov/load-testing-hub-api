from typing import NotRequired, TypedDict


class RatioFields(TypedDict):
    id: NotRequired[str]
    name: str
    ratio: float
    tasks: list["RatioFields"]


class NewRatioResult(TypedDict):
    load_test_result_id: int
    ratio_total: list[RatioFields]
    ratio_per_class: list[RatioFields]
