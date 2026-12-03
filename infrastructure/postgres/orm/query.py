from sqlalchemy.sql.base import ExecutableOption

from infrastructure.postgres.orm.types import ColumnExpressionType, QueryType


def build_query(
    query: QueryType,
    limit: int | None = None,
    offset: int | None = None,
    options: tuple[ExecutableOption, ...] | None = None,
    distinct: ColumnExpressionType | None = None,
    order_by: ColumnExpressionType | None = None,
    clause_filter: ColumnExpressionType | None = None,
) -> QueryType:
    if limit is not None:
        query = query.limit(limit)

    if offset:
        query = query.offset(offset)

    if options:
        query = query.options(*options)

    if order_by:
        query = query.order_by(*order_by)

    if distinct:
        query = query.distinct(*distinct)

    if clause_filter:
        query = query.filter(*clause_filter)

    return query
