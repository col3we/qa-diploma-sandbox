"""Configuration without embedded credentials or implicit dotenv loading."""

import os
from dataclasses import dataclass, field
from urllib.parse import urlparse


@dataclass(frozen=True)
class Settings:
    api_url: str = field(
        default_factory=lambda: os.getenv("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    )
    ui_url: str = field(
        default_factory=lambda: os.getenv("GITHUB_BASE_URL", "https://github.com").rstrip("/")
    )
    owner: str = field(default_factory=lambda: os.getenv("GITHUB_OWNER", "col3we"))
    repo: str = field(default_factory=lambda: os.getenv("GITHUB_REPO", "qa-diploma-sandbox"))
    token: str = field(default_factory=lambda: os.getenv("GITHUB_TOKEN", ""), repr=False)

    def __post_init__(self) -> None:
        """Prevent accidental transmission of the token to an unrelated host."""
        api = urlparse(self.api_url)
        if api.scheme != "https" or api.netloc != "api.github.com" or api.path:
            raise ValueError("GITHUB_API_URL must be https://api.github.com")
        ui = urlparse(self.ui_url)
        if ui.scheme != "https" or ui.netloc != "github.com" or ui.path:
            raise ValueError("GITHUB_BASE_URL must be https://github.com")
