from pydantic import BaseModel, ConfigDict


class QuerySchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class PaginationQuery(QuerySchema):
    limit: int = 50
    offset: int = 0
