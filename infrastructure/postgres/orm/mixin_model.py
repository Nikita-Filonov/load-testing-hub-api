from infrastructure.postgres.orm.create_model import CreateModel
from infrastructure.postgres.orm.delete_model import DeleteModel
from infrastructure.postgres.orm.filter_model import FilterModel
from infrastructure.postgres.orm.update_model import UpdateModel


class MixinModel(FilterModel, CreateModel, UpdateModel, DeleteModel):
    __abstract__ = True
