from functools import lru_cache

from pydantic import BaseModel, Field, HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class DatabaseClientConfig(BaseModel):
    port: int = Field(default=5432)
    host: str = Field(default="")
    driver: str = Field(default="postgresql+asyncpg")
    database: str = Field(default="")
    username: str = Field(default="")
    password: SecretStr = Field(default="", validate_default=True)

    @property
    def connection_url(self) -> URL:
        return URL.create(
            drivername=self.driver,
            username=self.username,
            password=self.password.get_secret_value(),
            host=self.host,
            port=self.port,
            database=self.database,
        )

    @property
    def postgres_url(self) -> str:
        return self.connection_url.render_as_string(hide_password=False)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="allow",
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter=".",
    )

    app_name: str = Field(default="Load testing hub API")
    app_logo_path: str = Field(default="/static/logo.png")

    postgres: DatabaseClientConfig = DatabaseClientConfig()

    kibana_url: HttpUrl | None = Field(default=None)
    grafana_url: HttpUrl | None = Field(default=None)
    kubernetes_url: HttpUrl | None = Field(default=None)

    @property
    def normalized_kibana_url(self) -> str:
        return str(self.kibana_url).rstrip("/")

    @property
    def normalized_grafana_url(self) -> str:
        return str(self.grafana_url).rstrip("/")

    @property
    def normalized_kubernetes_url(self) -> str:
        return str(self.kubernetes_url).rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
