from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "CodePulse API"
    DEBUG: bool = True
    FRONTEND_URL: str = "http://localhost:5173"

    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ---------------------------------------------------------------------------
    # Codeforces sync configuration
    # ---------------------------------------------------------------------------
    # Maximum number of submissions to import per sync run.  Pages of 100 are
    # fetched until this limit is reached or Codeforces returns an empty page.
    # Raise this value in .env (e.g. CODEFORCES_SUBMISSION_LIMIT=5000) to sync
    # a deeper history without changing code.
    CODEFORCES_SUBMISSION_LIMIT: int = 1000
    CODEFORCES_SUBMISSION_PAGE_SIZE: int = 100

    # ---------------------------------------------------------------------------
    # Gemini AI Coach configuration
    # ---------------------------------------------------------------------------
    # API key for Google Gemini (used for AI Coach features)
    # Get your key from: https://aistudio.google.com/app/apikey
    GEMINI_API_KEY: str | None = None
    # Select an API identifier verified with scripts/test_gemini_models.py.
    GEMINI_MODEL: str = ""
    # Optional fallback model tried when the primary model is unavailable
    # (e.g. 503 high-demand or 404 model-not-found). Must be verified against
    # BOTH client.models.generate_content (agent) and client.interactions.create
    # (chat) before enabling. Leave unset to disable fallback.
    GEMINI_FALLBACK_MODEL: str | None = None
    # Request timeout in seconds for Gemini API calls
    GEMINI_TIMEOUT_SECONDS: int = 30
    # Bounded retries with exponential backoff + jitter for transient provider
    # errors (503/429/timeout/network). Permanent errors (401/403/400) are
    # never retried.
    GEMINI_MAX_RETRIES: int = 1
    GEMINI_RETRY_BASE_DELAY_SECONDS: float = 0.5
    GEMINI_RETRY_MAX_DELAY_SECONDS: float = 8.0

    # ---------------------------------------------------------------------------
    # AI Coach caching & rate limiting (Stage 4)
    # ---------------------------------------------------------------------------
    # TTL for cached /ai-coach/recommend responses, in seconds (default 24h).
    AI_COACH_RECOMMEND_CACHE_TTL_SECONDS: int = 24 * 60 * 60
    GEMINI_REQUESTS_PER_MINUTE: int = 5
    GEMINI_REQUESTS_PER_DAY: int = 20
    # Per-user rate limits for the expensive AI Coach endpoints. These are
    # Per-user limits are in process. The global Gemini attempt budget above
    # is enforced atomically in PostgreSQL across workers and restarts.
    AI_COACH_RECOMMEND_RATE_LIMIT: int = 20
    AI_COACH_CHAT_RATE_LIMIT: int = 60
    AI_COACH_RATE_LIMIT_WINDOW_SECONDS: int = 60 * 60

    class Config:
        env_file = ".env"


settings = Settings()
