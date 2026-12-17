"""Application settings loaded from environment variables / .env."""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = REPO_ROOT / "backend"


class Settings(BaseSettings):
    """Runtime configuration. Every value can be overridden by an env var."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"), extra="ignore", case_sensitive=False, protected_namespaces=()
    )

    app_name: str = "Smart Agriculture API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"
    environment: str = "development"

    # ML artifacts
    model_path: Path = REPO_ROOT / "ml" / "outputs" / "export" / "model.keras"
    class_names_path: Path = REPO_ROOT / "ml" / "outputs" / "export" / "class_names.json"
    confidence_threshold: float = 0.60
    gradcam_layer: str = "Conv_1"

    # Uploads / validation
    max_upload_mb: float = 5.0
    min_image_width: int = 100
    min_image_height: int = 100
    upload_dir: Path = BACKEND_DIR / "storage" / "uploads"
    allowed_content_types: str = "image/jpeg,image/png,image/webp"

    # Storage
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'smart_agri.db').as_posix()}"

    # HTTP
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    cors_origin_regex: str = ""
    rate_limit_per_minute: int = 30
    log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        """CORS origins as a list."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_content_type_list(self) -> list[str]:
        """Accepted upload MIME types as a list."""
        return [t.strip().lower() for t in self.allowed_content_types.split(",") if t.strip()]


settings = Settings()
