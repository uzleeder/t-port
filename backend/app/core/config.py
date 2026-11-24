"""Application settings loaded from environment variables (prefix ``TPORT_``)."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import AliasChoices, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="TPORT_",
        env_file=".env",
        extra="ignore",
        env_ignore_empty=True,
        populate_by_name=True,
    )

    environment: Literal["development", "test", "production"] = "development"
    log_level: str = "INFO"
    log_format: Literal["text", "json"] = "text"

    # Comma-free JSON list in env, e.g. TPORT_CORS_ORIGINS='["https://tport.example"]'
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:2028"])

    # Local time zone used to decide what "today" means for date validation.
    market_timezone: str = "Asia/Tashkent"
    search_max_days_ahead: int = Field(default=90, ge=1, le=365)
    search_max_page_size: int = Field(default=50, ge=1, le=200)

    # Data freshness thresholds, measured from the time the provider data was retrieved.
    data_stale_after_seconds: int = Field(default=15 * 60, ge=1)
    data_expire_after_seconds: int = Field(default=6 * 60 * 60, ge=1)

    # Per-client fixed-window rate limit (in-memory; single-process only).
    rate_limit_per_minute: int = Field(default=120, ge=1)
    auth_rate_limit_per_minute: int = Field(default=10, ge=1)  # register/login/logout per IP
    ai_rate_limit_per_minute: int = Field(default=20, ge=1)
    # "database": auth/AI limits shared by all workers (PostgreSQL). "memory": per process only.
    rate_limit_backend: Literal["memory", "database"] = "database"
    # Failed logins per account (by email hash) before further attempts are refused for the window.
    login_failure_limit: int = Field(default=5, ge=1)
    login_failure_window_seconds: int = Field(default=15 * 60, ge=60)

    # Synthetic demo journeys. Unset = on in development/test, off in production. Turning it on in
    # production is refused at start-up: production must never show simulated journeys.
    enable_demo_provider: bool | None = None
    # "live": demo adapter generates data on request. "stored": serve the latest imported
    # snapshot from the database (populated by `python -m app.cli import-demo`).
    demo_provider_mode: Literal["live", "stored"] = "live"

    # --- database -------------------------------------------------------------------
    database_url: str = Field(
        default="postgresql+psycopg://tport:tport@127.0.0.1:5432/tport",
        validation_alias=AliasChoices("TPORT_DATABASE_URL", "DATABASE_URL"),
    )
    database_echo: bool = False

    @field_validator("database_url", mode="before")
    @classmethod
    def _postgres_driver(cls, value: str) -> str:
        # Neon/Supabase use standard PostgreSQL URLs; this app installs psycopg 3.
        for prefix in ("postgres://", "postgresql://"):
            if value.startswith(prefix):
                return "postgresql+psycopg://" + value[len(prefix) :]
        return value

    # --- sessions & auth ---------------------------------------------------------------
    session_cookie_name: str = "tport_session"
    csrf_cookie_name: str = "tport_csrf"
    session_ttl_hours: int = Field(default=24 * 14, ge=1, le=24 * 90)
    # Force the Secure cookie flag. Always on in production regardless of this value.
    cookie_secure: bool = False
    max_saved_journeys_per_user: int = Field(default=200, ge=1)

    # --- AI interpreter -------------------------------------------------------------------
    # T-AI uses no external AI inference APIs. "rules" = language layer + deterministic parser.
    # (The former "anthropic" engine was removed; setting it now fails at start-up.)
    ai_engine: Literal["rules"] = "rules"
    ai_max_input_chars: int = Field(default=500, ge=20, le=2000)
    # Typo-correction confidence: at or above `auto` a place name is corrected silently (and shown);
    # between `suggest` and `auto` T-AI asks "did you mean …?"; below `suggest` it is not used.
    ai_correction_auto: float = Field(default=0.84, gt=0, le=1)
    ai_correction_suggest: float = Field(default=0.72, gt=0, le=1)
    # Optional, operator-supplied prices (USD per million tokens) for the cost metric. Unset = no cost
    # metric; T-Port never assumes a price list.
    ai_input_usd_per_mtok: float | None = Field(default=None, ge=0)
    ai_output_usd_per_mtok: float | None = Field(default=None, ge=0)

    # --- multimodal routing ---------------------------------------------------------------
    transfer_min_minutes_same_station: int = Field(default=20, ge=0)
    transfer_min_minutes_station_change: int = Field(default=60, ge=0)
    transfer_min_minutes_to_flight: int = Field(default=120, ge=0)
    transfer_max_wait_minutes: int = Field(default=6 * 60, ge=30)

    # Bearer token for /health/providers and /metrics. Unset = those endpoints return 404.
    ops_token: SecretStr | None = Field(default=None, repr=False)

    # Lets a search pass simulate=stale|outage (demos, e2e tests, training). Never in production.
    enable_fault_simulation: bool = False
    # Registers a fictional, bookable TEST provider (booking.synthrail.test) so the booking hand-off
    # can be exercised in development and e2e tests. Never in production.
    enable_synthetic_booking: bool = False

    # Activity data retention (journey_searches, ai_requests); see `python -m app.cli purge-activity`.
    activity_retention_days: int = Field(default=180, ge=1)

    @model_validator(mode="after")
    def _production_safety(self) -> Settings:
        """Refuse to start in production with development defaults."""
        if self.enable_demo_provider is None:
            self.enable_demo_provider = self.environment != "production"
        if self.environment != "production":
            return self
        problems = []
        if self.enable_demo_provider:
            problems.append(
                "TPORT_ENABLE_DEMO_PROVIDER must be off (production never shows simulated journeys)"
            )
        if "tport:tport@" in self.database_url or "change-me" in self.database_url:
            problems.append("TPORT_DATABASE_URL uses a development password")
        if not self.cors_origins or any(not o.startswith("https://") for o in self.cors_origins):
            problems.append("TPORT_CORS_ORIGINS must list only https:// origins")
        if self.enable_fault_simulation:
            problems.append("TPORT_ENABLE_FAULT_SIMULATION must be off")
        if self.enable_synthetic_booking:
            problems.append("TPORT_ENABLE_SYNTHETIC_BOOKING must be off")
        if self.ops_token and len(self.ops_token.get_secret_value()) < 32:
            problems.append("TPORT_OPS_TOKEN must be at least 32 characters")
        if self.database_echo:
            problems.append("TPORT_DATABASE_ECHO must be off (it logs query parameters)")
        if problems:
            raise ValueError("Unsafe production configuration: " + "; ".join(problems))
        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def secure_cookies(self) -> bool:
        return self.is_production or self.cookie_secure


@lru_cache
def get_settings() -> Settings:
    return Settings()
