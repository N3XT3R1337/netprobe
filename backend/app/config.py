from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="NETPROBE_",
        case_sensitive=False,
    )

    app_name: str = "netprobe"
    app_version: str = "0.1.0"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000

    database_url: str = "sqlite+aiosqlite:///./netprobe.db"
    redis_url: str = "redis://localhost:6379/0"

    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    alert_webhook_url: str = ""

    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "netprobe@localhost"
    smtp_use_tls: bool = True

    scan_timeout: int = 30
    probe_interval: int = 60
    alert_check_interval: int = 30


settings = Settings()
