"""
Қолданба конфигурациясы.

Барлық баптаулар .env файлынан оқылады (pydantic-settings арқылы).
Бұл жалғыз жер — секреттерді немесе URL-дерді кодтың басқа жерінде қатаң (hardcode) жазбаймыз.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Қолданба туралы жалпы ақпарат ---
    APP_NAME: str = "CodeLab API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- PostgreSQL дерекқоры ---
    POSTGRES_USER: str = "codelab_user"
    POSTGRES_PASSWORD: str = "codelab_password"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "codelab_db"
    DATABASE_URL: str | None = None

    # --- JWT ---
    JWT_SECRET_KEY: str = "CHANGE_ME_super_secret_key_please_change_in_production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- CORS ---
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # --- AI Assistant ---
    # AI_PROVIDER: "mock" (кілтсіз-ақ демо-жауап), "openai" (OpenAI-үйлесімді
    # Chat Completions API) немесе "anthropic" (Claude Messages API).
    AI_PROVIDER: str = "mock"
    AI_API_KEY: str = ""
    AI_API_BASE_URL: str = ""
    AI_MODEL: str = "gpt-4o-mini"
    # Әр пайдаланушыға сағатына рұқсат етілген AI сұраныстарының максимал саны
    AI_RATE_LIMIT_PER_HOUR: int = 30

    # --- Code execution sandbox ---
    # "subprocess" — хост жүйеде timeout-пен тікелей орындау (Docker керек емес,
    #   жергілікті демо/оқу ортасы үшін әдепкі нұсқа).
    # "docker"     — әр submission үшін оқшауланған, желісіз, ресурс-лимитті
    #   Docker контейнерінде орындау (production-ға жақын, нақты sandbox).
    # "judge0"     — сыртқы Judge0 CE сервисіне (REST API) жіберіп орындату.
    CODE_EXECUTION_BACKEND: str = "subprocess"
    CODE_EXECUTION_TIMEOUT_SECONDS: int = 5
    CODE_EXECUTION_MEMORY_MB: int = 256
    CODE_EXECUTION_CPU_LIMIT: float = 1.0
    CODE_EXECUTION_PIDS_LIMIT: int = 64
    # Сервер root ретінде іске қосылса (мыс. Docker контейнерінде), студент
    # коды осы артықшылықсыз (unprivileged) пайдаланушы атынан орындалады.
    # Бос болса — сервер процесінің пайдаланушысы атынан (жергілікті әзірлеу).
    CODE_EXECUTION_RUN_AS_USER: str = ""

    # --- Бір сервисті орналастыру (Render т.б.) ---
    # Құрастырылған frontend (virtual-lab/dist) бумасы. Берілсе, FastAPI
    # API-мен қатар сайттың өзін де бір адрестен таратады.
    FRONTEND_DIST_DIR: str = ""
    # Демо аккаунттардың құпиясөзі (seed_data). Бос болса — "password123".
    # Ашық интернетке шығарғанда міндетті түрде өзгертіңіз.
    SEED_DEMO_PASSWORD: str = ""

    # --- Docker sandbox backend баптаулары ---
    DOCKER_PYTHON_IMAGE: str = "codelab-python-runner:latest"
    DOCKER_JAVASCRIPT_IMAGE: str = "codelab-node-runner:latest"

    # --- Judge0 backend баптаулары ---
    JUDGE0_URL: str = "http://localhost:2358"
    JUDGE0_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        """DATABASE_URL тікелей берілмесе, бөлек компоненттерден құрастырамыз."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Баптауларды кэштеп қайтарады (әр сұраныста қайта оқымау үшін)."""
    return Settings()


settings = get_settings()
