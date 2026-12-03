from tools.protocols import ProtocolType
from tools.schema.metrics.base import MetricsSchema
from tools.schema.metrics.content_length import ContentLengthSchema
from tools.schema.metrics.number_of_users import NumberOfUsersSchema


class ScenarioResultSettings(MetricsSchema, NumberOfUsersSchema): ...


class ScenarioMethodSettings(MetricsSchema, ContentLengthSchema):
    method: str
    protocol: ProtocolType = ProtocolType.GRPC
