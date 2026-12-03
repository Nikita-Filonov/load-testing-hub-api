from dataclasses import dataclass
from datetime import datetime
from itertools import groupby
from typing import Sequence

from sqlalchemy import ColumnElement, func, select, tuple_, update
from sqlalchemy.orm import joinedload

from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import MethodResultsModel
from infrastructure.postgres.models.base.content_length import (
    ContentLengthModelAverages,
    ContentLengthModelDict,
)
from infrastructure.postgres.models.base.metrics import (
    MetricsModelAverages,
    MetricsModelDict,
)
from infrastructure.postgres.models.base.status import ModelStatus
from infrastructure.postgres.repositories.base import BasePostgresRepository
from tools.protocols import MethodKey


@dataclass
class MethodResultsAverages(MetricsModelAverages, ContentLengthModelAverages): ...


class CreateMethodResultsModelDict(MetricsModelDict, ContentLengthModelDict):
    method: str
    protocol: str
    created_at: datetime

    service_id: int
    scenario_id: int
    load_test_result_id: int


class MethodResultsRepository(BasePostgresRepository[MethodResultsModel]):
    model = MethodResultsModel

    async def delete(
        self,
        service_id: int | None = None,
        scenario_id: int | None = None,
        load_test_result_id: int | None = None,
    ) -> None:
        filters: tuple[ColumnElement[bool], ...] = ()
        if service_id:
            filters += (self.model.service_id == service_id,)

        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        if load_test_result_id:
            filters += (self.model.load_test_result_id == load_test_result_id,)

        if not filters:
            return

        statement = (
            update(self.model).where(*filters).values(status=ModelStatus.DELETED)
        )
        await self.session.execute(statement)

    async def create_multiple(self, data: list[dict]) -> None:
        self.session.add_all([self.model(**row) for row in data])
        await self.session.flush()

    async def filter(
        self,
        method: str | None = None,
        service_id: int | None = None,
        scenario_id: int | None = None,
        end_datetime: datetime | None = None,
        start_datetime: datetime | None = None,
        protocol: str | None = None,
    ) -> Sequence[MethodResultsModel]:
        filters: tuple[ColumnElement[bool], ...] = (self.model.status == ModelStatus.ACTIVE,)
        if method:
            filters += (self.model.method == method,)

        if protocol is not None:
            filters += (self.model.protocol == protocol,)

        if service_id:
            filters += (self.model.service_id == service_id,)

        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        if end_datetime and start_datetime:
            filters += (self.model.created_at.between(start_datetime, end_datetime),)

        statement = select(self.model).where(*filters).order_by(self.model.created_at)
        return (await self.session.scalars(statement)).all()

    async def index_for_runs(
        self,
        load_test_result_ids: list[int],
        method: str,
        protocol: str,
    ) -> dict[int, MethodResultsModel]:
        if not load_test_result_ids:
            return {}

        statement = (
            select(self.model)
            .where(
                self.model.status == ModelStatus.ACTIVE,
                self.model.method == method,
                self.model.protocol == protocol,
                self.model.load_test_result_id.in_(load_test_result_ids),
            )
            .options(joinedload(self.model.load_test_result))
            .order_by(self.model.id)
        )
        results = (await self.session.scalars(statement)).all()
        return {result.id: result for result in results}

    async def filter_with_distinct_by_method(
        self,
        service_id: int,
        method: str | None = None,
        protocol: str | None = None,
        scenario_id: int | None = None,
        include_protocol_variants: bool = True,
    ) -> Sequence[MethodResultsModel]:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.status == ModelStatus.ACTIVE,
            self.model.service_id == service_id,
        )
        if method:
            filters += (func.lower(self.model.method).contains(method.lower()),)

        if protocol:
            filters += (self.model.protocol == protocol,)

        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        keys = (
            (self.model.method, self.model.protocol)
            if include_protocol_variants
            else (self.model.method,)
        )
        statement = (
            select(self.model)
            .where(*filters)
            .distinct(*keys)
            .order_by(*keys, self.model.id)
        )
        return (await self.session.scalars(statement)).all()

    async def filter_by_load_test_result_id(
        self, load_test_result_id: int
    ) -> Sequence[MethodResultsModel]:
        statement = (
            select(self.model)
            .where(
                self.model.status == ModelStatus.ACTIVE,
                self.model.load_test_result_id == load_test_result_id,
            )
            .order_by(self.model.method, self.model.id)
        )
        return (await self.session.scalars(statement)).all()

    async def group_by_run_id(
        self, load_test_result_ids: list[int]
    ) -> dict[int, Sequence[MethodResultsModel]]:
        statement = (
            select(self.model)
            .where(
                self.model.status == ModelStatus.ACTIVE,
                self.model.load_test_result_id.in_(load_test_result_ids),
            )
            .order_by(self.model.load_test_result_id, self.model.id)
        )
        results = (await self.session.scalars(statement)).all()

        return {
            load_test_result_id: list(group)
            for load_test_result_id, group in groupby(
                results, key=lambda r: r.load_test_result_id
            )
        }

    async def get_by_id(self, method_result_id: int) -> MethodResultsModel:
        statement = select(self.model).where(
            self.model.id == method_result_id, self.model.status == ModelStatus.ACTIVE
        )
        return (await self.session.execute(statement)).scalar_one()

    async def get_by_method(
        self,
        method: str,
        load_test_result_id: int | None = None,
        protocol: str | None = None,
    ) -> MethodResultsModel | None:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.method == method,
            self.model.status == ModelStatus.ACTIVE,
        )
        if load_test_result_id:
            filters += (self.model.load_test_result_id == load_test_result_id,)

        if protocol is not None:
            filters += (self.model.protocol == protocol,)

        statement = select(self.model).where(*filters).order_by(self.model.id).limit(1)
        return await self.session.scalar(statement)

    async def get_previous(
        self,
        method: str,
        protocol: str,
        service_id: int,
        scenario_id: int | None,
        method_result_id: int,
    ) -> MethodResultsModel | None:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.id < method_result_id,
            self.model.method == method,
            self.model.status == ModelStatus.ACTIVE,
            self.model.protocol == protocol,
            self.model.service_id == service_id,
        )
        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        statement = (
            select(self.model).where(*filters).order_by(self.model.id.desc()).limit(1)
        )
        return await self.session.scalar(statement)

    def _averages_scope(
        self,
        service_id: int,
        scenario_id: int | None,
        start_datetime: datetime | None,
        end_datetime: datetime | None,
    ) -> tuple[ColumnElement[bool], ...]:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.status == ModelStatus.ACTIVE,
            self.model.service_id == service_id,
        )
        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)
        if start_datetime and end_datetime:
            filters += (self.model.created_at.between(start_datetime, end_datetime),)
        return filters

    async def get_averages(
        self,
        method: str,
        service_id: int,
        protocol: str | None = None,
        scenario_id: int | None = None,
        end_datetime: datetime | None = None,
        start_datetime: datetime | None = None,
    ) -> MethodResultsAverages:
        filters = self._averages_scope(
            service_id=service_id,
            scenario_id=scenario_id,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
        )
        filters += (self.model.method == method,)
        if protocol:
            filters += (self.model.protocol == protocol,)
        columns = self.model.get_average_allowed_columns()
        statement = select(
            *(func.avg(column).label(column.key) for column in columns)
        ).where(*filters)
        averages = (await self.session.execute(statement)).mappings().one()
        return MethodResultsAverages(**averages)

    async def get_averages_for_method_results(
        self,
        results: Sequence[MethodResultsModel],
        service_id: int,
        scenario_id: int | None = None,
        end_datetime: datetime | None = None,
        start_datetime: datetime | None = None,
    ) -> dict[MethodResultsModel, MethodResultsAverages]:
        if not results:
            return {}

        columns = self.model.get_average_allowed_columns()
        metric_names = [column.key for column in columns]
        method = self.model.method
        protocol = self.model.protocol
        keys_by_result = {
            result: MethodKey(method=result.method, protocol=result.protocol)
            for result in results
        }
        distinct_keys = dict.fromkeys(keys_by_result.values())
        statement = (
            select(
                method,
                protocol,
                *(func.avg(column).label(column.key) for column in columns),
            )
            .where(
                *self._averages_scope(
                    service_id=service_id,
                    scenario_id=scenario_id,
                    start_datetime=start_datetime,
                    end_datetime=end_datetime,
                ),
                tuple_(method, protocol).in_(
                    [(key.method, key.protocol) for key in distinct_keys]
                ),
            )
            .group_by(method, protocol)
        )
        rows = await self.session.execute(statement)
        averages_by_method = {
            MethodKey(
                method=row["method"], protocol=row["protocol"]
            ): MethodResultsAverages(**{key: row[key] for key in metric_names})
            for row in rows.mappings()
        }
        empty = MethodResultsAverages(**dict.fromkeys(metric_names))
        return {
            result: averages_by_method.get(key, empty)
            for result, key in keys_by_result.items()
        }


async def get_method_results_repository(
    session: PostgresSession,
) -> MethodResultsRepository:
    return MethodResultsRepository(session=session)
