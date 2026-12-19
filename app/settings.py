from functools import lru_cache
from urllib.parse import urlparse

from pydantic import AliasChoices, Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict, NoDecode

from .database_url import normalize_database_url

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        # Pydantic reserves the model_ prefix, so llm_provider would never
        # read MODEL_PROVIDER. Opening the namespace lets BOTH spellings land
        # on the same field, which is what local-LLM docs actually use.
        protected_namespaces=(),
    )
    database_url: str = "sqlite+aiosqlite:///./data/dnd.db"

    @field_validator("database_url", mode="before")
    @classmethod
    def _normalize_database_url(cls, value: object) -> object:
        if isinstance(value, str):
            return normalize_database_url(value)
        return value
    db_pool_size: int = Field(default=10, validation_alias=AliasChoices("DB_POOL_SIZE", "db_pool_size"))
    db_max_overflow: int = Field(default=20, validation_alias=AliasChoices("DB_MAX_OVERFLOW", "db_max_overflow"))
    db_bootstrap: str = Field(
        default="create_all",
        validation_alias=AliasChoices("DB_BOOTSTRAP", "db_bootstrap"),
    )
    load_test_enabled: bool = Field(default=False, validation_alias=AliasChoices("LOAD_TEST_ENABLED", "load_test_enabled"))
    app_environment: str = Field(
        default="development",
        validation_alias=AliasChoices("APP_ENVIRONMENT", "app_environment", "APP_ENV", "app_env"),
    )
    e2e_hooks_enabled: bool = Field(
        default=False,
        validation_alias=AliasChoices("E2E_HOOKS_ENABLED", "e2e_hooks_enabled"),
    )
    api_url: str = "http://127.0.0.1:8000"
    mini_app_url: str = Field(default="", validation_alias=AliasChoices("MINI_APP_URL", "mini_app_url"))
    bot_token: str = ""
    bot_api_token: str = ""
    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-4o-mini"
    # Canonical name is llm_provider / LLM_PROVIDER, but the validation alias
    # also accepts the widely used MODEL_PROVIDER. Both spellings work.
    llm_provider: str = Field(default="fallback", validation_alias=AliasChoices(
        "LLM_PROVIDER", "llm_provider", "MODEL_PROVIDER", "model_provider"))
    ollama_url: str = Field(default="http://127.0.0.1:11434", validation_alias=AliasChoices(
        "OLLAMA_URL", "ollama_url", "OLLAMA_BASE_URL", "ollama_base_url"))
    ollama_model: str = Field(default="qwen2.5:7b", validation_alias=AliasChoices(
        "OLLAMA_MODEL", "ollama_model", "MODEL_NAME", "model_name"))
    # Seconds to wait for the local model before the offline storyteller takes
    # over. The connect step stays short; this is the READ budget, and an 8B
    # model on CPU needs a generous one (30-90s per turn is normal).
    ollama_timeout_s: float = 180.0
    llm_max_concurrency: int = 1
    llm_provider_chain: str = Field(
        default="nvidia,groq,cerebras,ollama",
        validation_alias=AliasChoices("LLM_PROVIDER_CHAIN", "llm_provider_chain"),
    )
    llm_read_timeout_s: float = Field(default=120.0, validation_alias=AliasChoices("LLM_READ_TIMEOUT_S", "llm_read_timeout_s"))
    paid_narration_strict: bool = Field(
        default=False,
        validation_alias=AliasChoices("PAID_NARRATION_STRICT", "paid_narration_strict"),
    )
    closed_beta_lite_only: bool = Field(
        default=True,
        validation_alias=AliasChoices("CLOSED_BETA_LITE_ONLY", "closed_beta_lite_only"),
    )
    telegram_stars_enabled: bool = Field(
        default=False,
        validation_alias=AliasChoices("TELEGRAM_STARS_ENABLED", "telegram_stars_enabled"),
    )
    nvidia_api_key: str = Field(
        default="",
        validation_alias=AliasChoices(
            "NVIDIA_API_KEY",
            "nvidia_api_key",
            "NVIDIA_NIM_API_KEY",
        ),
    )
    nvidia_base_url: str = Field(
        default="https://integrate.api.nvidia.com/v1",
        validation_alias=AliasChoices(
            "NVIDIA_BASE_URL",
            "nvidia_base_url",
            "NVIDIA_NIM_BASE_URL",
        ),
    )
    nvidia_model: str = Field(
        default="meta/llama3-8b-instruct",
        validation_alias=AliasChoices(
            "NVIDIA_MODEL",
            "nvidia_model",
            "NVIDIA_NIM_MODEL",
        ),
    )
    groq_api_key: str = Field(default="", validation_alias=AliasChoices("GROQ_API_KEY", "groq_api_key"))
    groq_base_url: str = Field(
        default="https://api.groq.com/openai/v1",
        validation_alias=AliasChoices("GROQ_BASE_URL", "groq_base_url"),
    )
    groq_model: str = Field(
        default="llama-3.1-8b-instant",
        validation_alias=AliasChoices("GROQ_MODEL", "groq_model"),
    )
    cerebras_api_key: str = Field(default="", validation_alias=AliasChoices("CEREBRAS_API_KEY", "cerebras_api_key"))
    cerebras_base_url: str = Field(
        default="https://api.cerebras.ai/v1",
        validation_alias=AliasChoices("CEREBRAS_BASE_URL", "cerebras_base_url"),
    )
    cerebras_model: str = Field(
        default="llama3.1-8b",
        validation_alias=AliasChoices("CEREBRAS_MODEL", "cerebras_model"),
    )
    openrouter_base_url: str = Field(
        default="https://openrouter.ai/api/v1",
        validation_alias=AliasChoices("OPENROUTER_BASE_URL", "openrouter_base_url"),
    )

    @model_validator(mode="before")
    @classmethod
    def _apply_legacy_aliases(cls, data):
        """Honour the short env names people actually put in `.env`.

        Canonical keys are LLM_PROVIDER / OLLAMA_URL / OLLAMA_MODEL. Older docs
        and many setups use MODEL_PROVIDER / MODEL_NAME / OLLAMA_BASE_URL; those
        are read as fallbacks so an existing `.env` configured for Ollama
        actually reaches the narrator instead of being silently ignored.
        Canonical names always win.
        """
        import os

        def _env(*names: str) -> str | None:
            for env_name in names:
                value = os.getenv(env_name)
                if value is not None and value.strip() != "":
                    return value.strip()
            return None

        # `data` holds what the settings sources already parsed (env + .env).
        values = dict(data) if isinstance(data, dict) else {}

        def _set(field: str, canonical: str, *legacy: str) -> None:
            if values.get(field) or _env(canonical):
                return
            for name in legacy:
                from_env = _env(name)
                if from_env:
                    values[field] = from_env
                    return
            for name in legacy:
                if values.get(name):
                    values[field] = values[name]
                    return

        _set("llm_provider", "LLM_PROVIDER", "MODEL_PROVIDER")
        _set("ollama_url", "OLLAMA_URL", "OLLAMA_BASE_URL")
        _set("ollama_model", "OLLAMA_MODEL", "MODEL_NAME")
        _set("nvidia_api_key", "NVIDIA_API_KEY", "NVIDIA_NIM_API_KEY")
        _set("nvidia_base_url", "NVIDIA_BASE_URL", "NVIDIA_NIM_BASE_URL")
        _set("nvidia_model", "NVIDIA_MODEL", "NVIDIA_NIM_MODEL")
        return values

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    auth_rate_limit: str = Field(
        default="10/minute",
        validation_alias=AliasChoices("AUTH_RATE_LIMIT", "auth_rate_limit"),
    )
    action_rate_limit: str = Field(
        default="30/minute",
        validation_alias=AliasChoices("ACTION_RATE_LIMIT", "action_rate_limit"),
    )
    read_rate_limit: str = Field(
        default="120/minute",
        validation_alias=AliasChoices("READ_RATE_LIMIT", "read_rate_limit"),
    )
    economy_tier_rate_limit: str = Field(
        default="20/minute",
        validation_alias=AliasChoices("ECONOMY_TIER_RATE_LIMIT", "economy_tier_rate_limit"),
    )
    character_create_rate_limit: str = Field(
        default="15/minute",
        validation_alias=AliasChoices("CHARACTER_CREATE_RATE_LIMIT", "character_create_rate_limit"),
    )
    playtest_feedback_rate_limit: str = Field(
        default="10/minute",
        validation_alias=AliasChoices("PLAYTEST_FEEDBACK_RATE_LIMIT", "playtest_feedback_rate_limit"),
    )
    # Empty by default: with no token configured, admin-only routes stay closed.
    admin_token: str = Field(default="", validation_alias=AliasChoices(
        "ADMIN_TOKEN", "admin_token", "ADMIN_API_KEY", "admin_api_key",
    ))
    privacy_contact_label: str = Field(
        default="Project maintainer",
        validation_alias=AliasChoices("PRIVACY_CONTACT_LABEL", "privacy_contact_label"),
    )
    privacy_contact_url: str = Field(
        default="https://github.com/RadaCz/DoupeDraka/issues",
        validation_alias=AliasChoices("PRIVACY_CONTACT_URL", "privacy_contact_url"),
    )

    @field_validator("db_bootstrap")
    @classmethod
    def validate_db_bootstrap(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in {"create_all", "none"}:
            raise ValueError("DB_BOOTSTRAP must be create_all or none")
        return normalized

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, value: str) -> str:
        origins = [origin.strip() for origin in value.split(",") if origin.strip()]
        for origin in origins:
            parsed = urlparse(origin)
            if (
                origin == "*"
                or parsed.scheme not in {"http", "https"}
                or not parsed.netloc
                or parsed.path not in {"", "/"}
                or parsed.query
                or parsed.fragment
            ):
                raise ValueError("CORS_ORIGINS must contain explicit HTTP(S) origins, not paths or wildcards")
        return value

    @property
    def origins(self) -> list[str]: return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

@lru_cache
def get_settings() -> Settings: return Settings()
