from pydantic import BaseModel, ConfigDict


class QuerySchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
