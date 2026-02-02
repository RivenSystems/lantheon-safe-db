"""Configuration settings for the SAFE scraper"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuration class for SAFE scraper"""

    BASE_URL: str = "https://safe.lanl.gov"
    LOGIN_URL: str = f"{BASE_URL}/login"
    BROWSE_DATA_URL: str = f"{BASE_URL}/br"

    # Authentication
    USERNAME: Optional[str] = os.getenv("SAFE_USERNAME")
    PASSWORD: Optional[str] = os.getenv("SAFE_PASSWORD")

    # Output directory
    OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "data"))

    # Request settings
    TIMEOUT: int = 30
    MAX_RETRIES: int = 3

    @classmethod
    def validate(cls) -> None:
        """Validate required configuration"""
        if not cls.USERNAME or not cls.PASSWORD:
            raise ValueError(
                "SAFE_USERNAME and SAFE_PASSWORD must be set in environment variables"
            )

        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
