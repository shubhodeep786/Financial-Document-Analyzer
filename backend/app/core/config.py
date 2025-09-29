from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, Final

class Settings(BaseSettings):
    # Database
    mongodb_url: str = "mongodb://localhost:27017"

    # Authentication
    secret_key: str = "your-super-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # OpenAI API
    openai_api_key: Optional[str] = None

    # Serper API
    serper_api_key: Optional[str] = None

    # File processing
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    max_query_length: int = 1000
    analysis_timeout: int = 300  # 5 minutes
    allowed_mime_types: list[str] = ["application/pdf"]

    # PDF processing
    max_pdf_pages: int = 200
    min_extracted_text_length: int = 100

    # Rate limiting
    rate_limit_requests: int = 10
    rate_limit_window: str = "minute"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()

# Constants for backward compatibility and easy access
MAX_FILE_SIZE: Final[int] = settings.max_file_size
MAX_QUERY_LENGTH: Final[int] = settings.max_query_length
ANALYSIS_TIMEOUT: Final[int] = settings.analysis_timeout
ALLOWED_MIME_TYPES: Final[list[str]] = settings.allowed_mime_types
DEFAULT_QUERY: Final[str] = "Analyze this financial document for investment insights"