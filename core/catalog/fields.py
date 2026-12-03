from typing import TypedDict

from core.results.ratios import RatioFields


class NewService(TypedDict):
    url: str
    name: str
    cluster: str
    namespace: str


class ServicePatch(TypedDict, total=False):
    url: str | None
    name: str | None
    cluster: str | None
    namespace: str | None


class NewScenario(TypedDict):
    service_id: int
    name: str
    file: str
    tags: list[str]
    version: str
    ratio_total: list[RatioFields]
    ratio_per_class: list[RatioFields]
    number_of_users: int
    runtime_duration: str


class ScenarioPatch(TypedDict, total=False):
    name: str | None
    file: str | None
    tags: list[str] | None
    version: str | None
    ratio_total: list[RatioFields] | None
    ratio_per_class: list[RatioFields] | None
    number_of_users: int | None
    runtime_duration: str | None
