from enum import Enum


class ProtocolType(str, Enum):
    HTTP = "http"
    GRPC = "grpc"
    KAFKA = "kafka"


def short_method_name(*, method: str, protocol: str) -> str:
    if protocol == ProtocolType.GRPC:
        return method.rsplit("/", 1)[-1]
    return method
