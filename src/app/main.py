"""Main entry point for the SAFE scraper"""

import logging
import sys
from pathlib import Path

from rich.console import Console
from rich.logging import RichHandler

from .config import Config
from .services import SafeScraper

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True)],
)

logger = logging.getLogger(__name__)
console = Console()


def main() -> int:
    """Main function to run the scraper"""
    try:
        # Validate configuration
        Config.validate()

        console.print("\n[bold blue]SAFE LANL Database Scraper[/bold blue]\n")
        console.print(f"Output directory: {Config.OUTPUT_DIR.absolute()}\n")

        # Create and run scraper
        with SafeScraper() as scraper:
            stats = scraper.scrape_all()

        console.print("\n[bold green]✓ Scraping completed successfully![/bold green]")
        console.print(
            f"CSV files saved to: [cyan]{Config.OUTPUT_DIR.absolute()}[/cyan]\n"
        )

        return 0

    except ValueError as e:
        console.print(f"\n[red]Configuration error: {e}[/red]")
        console.print(
            "\nPlease set SAFE_USERNAME and SAFE_PASSWORD environment variables"
        )
        console.print("or create a .env file with these values.\n")
        return 1

    except RuntimeError as e:
        console.print(f"\n[red]Runtime error: {e}[/red]\n")
        return 1

    except KeyboardInterrupt:
        console.print("\n\n[yellow]Scraping interrupted by user[/yellow]\n")
        return 130

    except Exception as e:
        logger.exception("Unexpected error occurred")
        console.print(f"\n[red]Unexpected error: {e}[/red]\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
