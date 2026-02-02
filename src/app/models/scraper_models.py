"""Data models for the SAFE scraper"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class DataCategory(str, Enum):
    """Categories of data in the SAFE database"""

    EXTRACTANT = "extractants"
    ORGANIC_DILUENT = "organic_diluents"
    METAL = "metals"


@dataclass
class ScrapedItem:
    """Represents an item to be scraped from the SAFE database"""

    name: str
    category: DataCategory
    url: str
    csv_downloaded: bool = False
    error_message: Optional[str] = None

    def __str__(self) -> str:
        status = "✓" if self.csv_downloaded else "✗"
        return f"{status} [{self.category.value}] {self.name}"
