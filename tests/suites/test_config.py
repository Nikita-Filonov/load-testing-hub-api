from config import DatabaseClientConfig, Settings


def test_postgres_url_uses_configured_connection_fields() -> None:
    config = DatabaseClientConfig(
        host="db.internal",
        port=5433,
        database="load_tests",
        username="reader",
        password="secret",
    )

    assert (
        config.postgres_url
        == "postgresql+asyncpg://reader:secret@db.internal:5433/load_tests"
    )


def test_settings_read_nested_postgres_environment(monkeypatch) -> None:
    monkeypatch.setenv("POSTGRES.HOST", "postgres")
    monkeypatch.setenv("POSTGRES.DATABASE", "hub")
    monkeypatch.setenv("POSTGRES.USERNAME", "hub_user")
    monkeypatch.setenv("POSTGRES.PASSWORD", "password")

    settings = Settings(_env_file=None)

    assert settings.postgres.host == "postgres"
    assert settings.postgres.database == "hub"
    assert (
        settings.postgres.postgres_url
        == "postgresql+asyncpg://hub_user:password@postgres:5432/hub"
    )


def test_postgres_url_round_trips_credentials_with_reserved_characters() -> None:
    from sqlalchemy.engine import make_url

    config = DatabaseClientConfig(
        username="hub@ci",
        password="safe:test/only#2026%",
        host="localhost",
        database="hub",
    )
    url = make_url(config.postgres_url)
    assert url.username == "hub@ci"
    assert url.password == "safe:test/only#2026%"


def test_postgres_url_accepts_missing_password() -> None:
    assert DatabaseClientConfig().connection_url.password == ""
