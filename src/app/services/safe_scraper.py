"""Main scraper service for SAFE LANL database"""

import json
import logging
import re
import time
from io import StringIO
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urljoin, quote

import httpx
import pandas as pd
from bs4 import BeautifulSoup
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from ..config import Config
from ..models import DataCategory, ScrapedItem

logger = logging.getLogger(__name__)
console = Console()


class SafeScraper:
    """Scraper for the SAFE LANL database"""

    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        """Initialize the scraper with credentials"""
        self.username = username or Config.USERNAME
        self.password = password or Config.PASSWORD

        if not self.username or not self.password:
            raise ValueError("Username and password are required")

        self.client = httpx.Client(
            timeout=Config.TIMEOUT,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            },
        )
        self.base_url = Config.BASE_URL
        self.is_authenticated = False

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

    def close(self) -> None:
        """Close the HTTP client"""
        self.client.close()

    def authenticate(self) -> bool:
        """Authenticate with the SAFE website"""
        try:
            console.print("[yellow]Authenticating with SAFE...[/yellow]")

            # First, get the login page to retrieve any CSRF tokens
            login_page = self.client.get(Config.LOGIN_URL)
            login_page.raise_for_status()

            soup = BeautifulSoup(login_page.content, "lxml")

            # Look for CSRF token (common field names)
            csrf_token = None
            for token_name in ["csrf_token", "_csrf_token", "authenticity_token"]:
                token_input = soup.find("input", {"name": token_name})
                if token_input:
                    csrf_token = token_input.get("value")
                    break

            # Prepare login data
            # SAFE uses 'email' field instead of 'username'
            login_data = {
                "email": self.username,
                "password": self.password,
            }

            if csrf_token:
                login_data["csrf_token"] = csrf_token

            # Submit login form
            response = self.client.post(Config.LOGIN_URL, data=login_data)
            response.raise_for_status()

            # Check if login was successful
            # Usually, successful login redirects or sets cookies
            self.is_authenticated = "logout" in response.text.lower() or len(
                self.client.cookies
            ) > 0

            if self.is_authenticated:
                console.print("[green]✓ Authentication successful[/green]")
            else:
                console.print("[red]✗ Authentication failed[/red]")

            return self.is_authenticated

        except httpx.HTTPError as e:
            logger.error(f"Authentication error: {e}")
            console.print(f"[red]✗ Authentication error: {e}[/red]")
            return False

    def get_browse_page(self) -> BeautifulSoup:
        """Get the browse data page"""
        response = self.client.get(f"{self.base_url}/br")
        response.raise_for_status()
        return BeautifulSoup(response.content, "lxml")

    def extract_items_from_category(
        self, soup: BeautifulSoup, category: DataCategory, page_content: str = ""
    ) -> List[ScrapedItem]:
        """Extract all items from a specific category on the browse page"""
        items: List[ScrapedItem] = []

        # URL patterns for each category
        category_url_patterns = {
            DataCategory.EXTRACTANT: "Extractant_Name",
            DataCategory.ORGANIC_DILUENT: "Solvent_Name",  # Note: Organic Diluent uses Solvent_Name
            DataCategory.METAL: "Metal",
        }

        url_pattern = category_url_patterns.get(category)
        if not url_pattern:
            return items

        # Special handling for extractants - they're in JavaScript, not HTML links
        if category == DataCategory.EXTRACTANT:
            # Extract extractant names from JavaScript molecules array
            match = re.search(r'const molecules = (\[.*?\]);', page_content, re.DOTALL)
            if match:
                try:
                    molecules_json = match.group(1)
                    molecules = json.loads(molecules_json)
                    for mol in molecules:
                        name = mol['name'].strip()
                        # Construct URL for this extractant
                        full_url = f"{self.base_url}/data/Extractant_Name/{quote(name)}"
                        items.append(ScrapedItem(name=name, category=category, url=full_url))
                except (json.JSONDecodeError, KeyError) as e:
                    logger.error(f"Error parsing extractants from JavaScript: {e}")
            return items

        # For other categories, find HTML links
        for link in soup.find_all("a", href=True):
            href = link.get("href", "")
            text = link.get_text(strip=True)

            # Skip empty links or "All ..." links
            if not text or text.startswith("All "):
                continue

            # Check if this link matches the category URL pattern
            if f"/data/{url_pattern}/" in href:
                full_url = urljoin(self.base_url, href)
                items.append(ScrapedItem(name=text, category=category, url=full_url))

        return items

    def get_all_items(self) -> Dict[DataCategory, List[ScrapedItem]]:
        """Get all items from all categories"""
        console.print("[yellow]Fetching browse page...[/yellow]")
        response = self.client.get(f"{self.base_url}/br")
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "lxml")
        page_content = response.text

        all_items: Dict[DataCategory, List[ScrapedItem]] = {}

        for category in DataCategory:
            console.print(f"[cyan]Extracting {category.value}...[/cyan]")
            items = self.extract_items_from_category(soup, category, page_content)
            all_items[category] = items
            console.print(f"  Found {len(items)} {category.value}")

        return all_items

    def download_csv_for_item(self, item: ScrapedItem) -> bool:
        """Download CSV file for a specific item"""
        try:
            # Construct CSV download URL from item URL
            # Item URL format: https://safe.lanl.gov/data/{Category}/{Name}
            # Download URL format: https://safe.lanl.gov/data-page-download-csv/{Category}/{Name}

            # Parse the item URL to extract category and name
            from urllib.parse import urlparse
            parsed_url = urlparse(item.url)
            path_parts = parsed_url.path.split("/")

            # Path should be: ['', 'data', '{Category}', '{Name}']
            if len(path_parts) >= 4:
                category_part = path_parts[2]  # e.g., "Extractant_Name", "Solvent_Name", "Metal"
                item_name = path_parts[3]       # e.g., "DHOA", "benzene", "Ce"

                # Construct download URL
                csv_url = f"{self.base_url}/data-page-download-csv/{category_part}/{item_name}"
            else:
                logger.error(f"Could not parse URL for {item.name}: {item.url}")
                return False

            # Download the CSV
            csv_response = self.client.get(csv_url)
            csv_response.raise_for_status()

            # Load CSV into pandas DataFrame
            try:
                df = pd.read_csv(StringIO(csv_response.text))
            except pd.errors.EmptyDataError:
                logger.warning(f"Empty CSV file for {item.name}")
                return False

            # Add metadata columns at the beginning
            # Determine category display name
            category_names = {
                DataCategory.EXTRACTANT: "Extractant",
                DataCategory.ORGANIC_DILUENT: "Organic Diluent",
                DataCategory.METAL: "Metal",
            }
            category_display = category_names.get(item.category, item.category.value)

            # Insert metadata columns at the start of the DataFrame
            df.insert(0, "source_category", category_display)
            df.insert(1, "source_name", item.name)

            # Save the enhanced CSV file
            output_dir = Config.OUTPUT_DIR / item.category.value
            output_dir.mkdir(parents=True, exist_ok=True)

            # Sanitize filename
            safe_filename = "".join(
                c for c in item.name if c.isalnum() or c in (" ", "-", "_")
            ).rstrip()
            csv_path = output_dir / f"{safe_filename}.csv"

            # Save with metadata columns
            df.to_csv(csv_path, index=False)

            item.csv_downloaded = True
            logger.info(f"Downloaded CSV for {item.name} to {csv_path}")
            return True

        except httpx.HTTPError as e:
            error_msg = f"HTTP error downloading {item.name}: {e}"
            logger.error(error_msg)
            item.error_message = str(e)
            return False
        except Exception as e:
            error_msg = f"Error downloading {item.name}: {e}"
            logger.error(error_msg)
            item.error_message = str(e)
            return False

    def scrape_all(self) -> Dict[str, int]:
        """Scrape all data from the SAFE database"""
        if not self.is_authenticated:
            if not self.authenticate():
                raise RuntimeError("Authentication failed")

        # Get all items
        all_items = self.get_all_items()

        # Count totals
        total_items = sum(len(items) for items in all_items.values())
        console.print(f"\n[bold]Total items to download: {total_items}[/bold]\n")

        # Download CSVs for all items
        stats = {"success": 0, "failed": 0}

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            for category, items in all_items.items():
                task = progress.add_task(
                    f"Downloading {category.value}...", total=len(items)
                )

                for item in items:
                    progress.update(
                        task, description=f"Downloading {category.value}: {item.name}"
                    )

                    if self.download_csv_for_item(item):
                        stats["success"] += 1
                    else:
                        stats["failed"] += 1

                    progress.advance(task)

                    # Be polite - add a small delay between requests
                    time.sleep(0.5)

        # Print summary
        console.print("\n[bold green]Download Summary:[/bold green]")
        console.print(f"  ✓ Successful: {stats['success']}")
        console.print(f"  ✗ Failed: {stats['failed']}")

        return stats
