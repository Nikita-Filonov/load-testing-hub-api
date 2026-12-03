from datetime import datetime

from core.metrics import ContentLengthFields, MetricsFields, NumberOfUsersFields


class HistorySample(MetricsFields, ContentLengthFields, NumberOfUsersFields):
    datetime: datetime
