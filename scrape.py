#!/usr/bin/env python3
"""Convenience script to run the SAFE scraper from the project root"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from app.main import main

if __name__ == "__main__":
    sys.exit(main())
