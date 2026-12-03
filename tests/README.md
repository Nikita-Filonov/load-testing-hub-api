# Tests

`tests/suites` mirrors the application domains. Unit tests exercise calculations, schemas and controllers with small fixtures in `tests/fixtures`. HTTP contract tests in `tests/suites/api` send requests through the FastAPI application and use PostgreSQL for persistence. The public OpenAPI snapshot records paths, methods, query aliases, payload envelopes and success statuses. An asterisk marks a required field.

Install the development checks, then run mypy on the application and pytest on the unit suite and OpenAPI contract.

```sh
python -m pip install '.[test,lint]'
python -m mypy
python -m pytest -m 'not integration'
```

Use a dedicated PostgreSQL test instance for the HTTP suite. The connection role needs permission to create a database. The suite creates a uniquely named database, applies Alembic migrations and drops that database on exit. Each test rolls back its own transaction.

```sh
HUB_TEST_POSTGRES_DSN=postgresql+asyncpg://postgres:postgres@127.0.0.1:5432/postgres \
  python -m pytest tests/suites/api
```

CI supplies PostgreSQL and runs both suites with coverage.
