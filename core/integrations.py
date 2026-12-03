from typing import TypedDict


class NewIntegration(TypedDict):
    name: str
    service_id: int
    system_type: str
    order_index: int
    url_template: str
    environment_type: str


class IntegrationPatch(TypedDict, total=False):
    name: str | None
    system_type: str | None
    order_index: int | None
    url_template: str | None
    environment_type: str | None
