from dataclasses import dataclass
from datetime import datetime
from typing import Sequence

from sqlalchemy import ColumnElement, func, insert, select, update
from sqlalchemy.orm import joinedload

from core.pagination import Page
from core.results.fields import NewRunResult, RunResultPatch
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import LoadTestResultsModel
from infrastructure.postgres.models.base.metrics import MetricsModelAverages
from infrastructure.postgres.models.base.number_of_users import (
    NumberOfUsersModelAverages,
)
from infrastructure.postgres.models.base.status import ModelStatus
from infrastructure.postgres.repositories.base import BasePostgresRepository


@dataclass
class LoadTestResultsAverages(MetricsModelAverages, NumberOfUsersModelAverages): ...


class LoadTestResultsRepository(BasePostgresRepository[LoadTestResultsModel]):
    model = LoadTestResultsModel

    async def create(self, data: NewRunResult) -> LoadTestResultsModel:
        statement = insert(self.model).values(**data).returning(self.model)
        return (await self.session.execute(statement)).scalar_one()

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
            filters += (self.model.id == load_test_result_id,)

        if not filters:
            return

        statement = (
            update(self.model).where(*filters).values(status=ModelStatus.DELETED)
        )
        await self.session.execute(statement)

    async def update(
        self, load_test_result_id: int, data: RunResultPatch
    ) -> LoadTestResultsModel | None:
        statement = (
            update(self.model)
            .where(
                self.model.id == load_test_result_id,
                self.model.status == ModelStatus.ACTIVE,
            )
            .values(**data)
            .returning(self.model)
        )
        return await self.session.scalar(statement)

    async def filter(
        self,
        service_id: int | None = None,
        scenario_id: int | None = None,
        end_datetime: datetime | None = None,
        start_datetime: datetime | None = None,
    ) -> Sequence[LoadTestResultsModel]:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.status == ModelStatus.ACTIVE,
        )
        if service_id:
            filters += (self.model.service_id == service_id,)

        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        if end_datetime and start_datetime:
            filters += (self.model.created_at.between(start_datetime, end_datetime),)

        statement = select(self.model).where(*filters).order_by(self.model.created_at)
        return (await self.session.scalars(statement)).all()

    async def filter_with_pagination(
        self,
        limit: int,
        offset: int,
        service_id: int,
        started_at: datetime | None,
        finished_at: datetime | None,
        scenario_id: int | None,
        trigger_ci_project_version: str | None,
    ) -> Page[LoadTestResultsModel]:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.status == ModelStatus.ACTIVE,
            self.model.service_id == service_id,
        )
        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        if started_at:
            filters += (self.model.started_at > started_at,)

        if finished_at:
            filters += (self.model.finished_at < finished_at,)

        if trigger_ci_project_version:
            filters += (
                func.lower(self.model.trigger_ci_project_version).contains(
                    trigger_ci_project_version.lower()
                ),
            )

        statement = (
            select(self.model)
            .where(*filters)
            .options(joinedload(self.model.service), joinedload(self.model.scenario))
            .order_by(self.model.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        results = (await self.session.scalars(statement)).all()
        count_statement = select(func.count(self.model.id)).where(*filters)
        total_results = (await self.session.execute(count_statement)).scalar_one()

        return Page(items=results, total=total_results)

    async def get_by_id(self, load_test_result_id: int) -> LoadTestResultsModel:
        statement = (
            select(self.model)
            .where(
                self.model.id == load_test_result_id,
                self.model.status == ModelStatus.ACTIVE,
            )
            .options(joinedload(self.model.service), joinedload(self.model.scenario))
        )
        return (await self.session.execute(statement)).scalar_one()

    async def get_previous(
        self, service_id: int, scenario_id: int | None, load_test_result_id: int
    ) -> LoadTestResultsModel | None:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.id < load_test_result_id,
            self.model.status == ModelStatus.ACTIVE,
            self.model.service_id == service_id,
        )
        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        statement = (
            select(self.model).where(*filters).order_by(self.model.id.desc()).limit(1)
        )
        return await self.session.scalar(statement)

    async def filter_by_ids(self, ids: list[int]) -> Sequence[LoadTestResultsModel]:
        statement = (
            select(self.model)
            .where(self.model.id.in_(ids), self.model.status == ModelStatus.ACTIVE)
            .options(joinedload(self.model.service), joinedload(self.model.scenario))
        )
        return (await self.session.scalars(statement)).all()

    async def index_by_ids(self, ids: list[int]) -> dict[int, LoadTestResultsModel]:
        statement = (
            select(self.model)
            .where(self.model.id.in_(ids), self.model.status == ModelStatus.ACTIVE)
            .order_by(self.model.id.asc())
        )
        results = (await self.session.scalars(statement)).all()

        return {result.id: result for result in results}

    async def get_averages(
        self,
        service_id: int,
        scenario_id: int | None = None,
        end_datetime: datetime | None = None,
        start_datetime: datetime | None = None,
    ) -> LoadTestResultsAverages:
        filters: tuple[ColumnElement[bool], ...] = (
            self.model.service_id == service_id,
            self.model.status == ModelStatus.ACTIVE,
        )
        if scenario_id:
            filters += (self.model.scenario_id == scenario_id,)

        if end_datetime and start_datetime:
            filters += (self.model.created_at.between(start_datetime, end_datetime),)

        columns = self.model.get_average_allowed_columns()
        statement = select(
            *(func.avg(column).label(column.key) for column in columns)
        ).where(*filters)
        averages = (await self.session.execute(statement)).mappings().one()

        return LoadTestResultsAverages(**averages)


async def get_load_test_results_repository(
    session: PostgresSession,
) -> LoadTestResultsRepository:
    return LoadTestResultsRepository(session=session)
