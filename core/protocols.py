from dataclasses import dataclass
from enum import Enum


class ProtocolType(str, Enum):
    HTTP = "http"
    GRPC = "grpc"
    KAFKA = "kafka"


@dataclass(frozen=True, slots=True, kw_only=True)
class MethodKey:
    method: str
    protocol: str


def short_method_name(*, method: str, protocol: str) -> str:
    if protocol == ProtocolType.GRPC:
        return method.rsplit("/", 1)[-1]
    return method
