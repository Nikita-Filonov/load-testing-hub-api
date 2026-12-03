from sqlalchemy import String, column, select, table
from sqlalchemy.dialects import postgresql

from utils.clients.postgres.query import build_query

runs = table("runs", column("id"), column("version", String))


async def test_build_query_preserves_filter_order_and_pagination() -> None:
    query = await build_query(
        select(runs.c.id),
        limit=20,
        offset=40,
        order_by=(runs.c.id.desc(),),
        clause_filter=(runs.c.version == "checkout-v2",),
    )
    sql = str(
        query.compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )

    assert " ".join(sql.split()) == (
        "SELECT runs.id FROM runs WHERE runs.version = 'checkout-v2' ORDER BY runs.id DESC LIMIT 20 OFFSET 40"
    )


async def test_build_query_can_leave_the_original_statement_unfiltered() -> None:
    original = select(runs)
    assert await build_query(original, offset=0) is original


async def test_build_query_applies_postgres_distinct_on_for_grouped_results() -> None:
    query = await build_query(
        select(runs),
        distinct=(runs.c.version,),
        order_by=(runs.c.version, runs.c.id.desc()),
    )
    sql = str(query.compile(dialect=postgresql.dialect()))
    assert "SELECT DISTINCT ON (runs.version)" in sql
    assert sql.endswith("ORDER BY runs.version, runs.id DESC")
