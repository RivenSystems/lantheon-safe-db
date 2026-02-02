# SAFE LANL Database Scraper

Automated web scraper for downloading CSV data from the SAFE (Separation Archive for Elements) LANL database.

## Features

- Authenticates with the SAFE LANL website
- Scrapes all data from three categories:
  - Extractants
  - Organic Diluents
  - Metals
- Downloads CSV files for each item
- **Adds metadata columns** to each CSV:
  - `source_category`: The category (Extractant, Organic Diluent, or Metal)
  - `source_name`: The specific item name (e.g., DHOA, benzene, Ce)
- Organizes downloads into category folders
- Progress tracking with rich console output

## Setup

1. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure credentials:**

   Create a `.env` file in the project root (you can copy from `.env.example`):
   ```bash
   SAFE_USERNAME=your_username
   SAFE_PASSWORD=your_password
   OUTPUT_DIR=data
   ```

   Or set environment variables directly:
   ```bash
   export SAFE_USERNAME="your_username"
   export SAFE_PASSWORD="your_password"
   ```

## Usage

Run the scraper:

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run the scraper
python scrape.py
```

Or from the src directory:

```bash
python -m app.main
```

### Combining All CSVs (Optional)

After downloading, you can combine all CSVs into one master file:

```bash
python combine_csvs.py
```

This creates `data/combined_data.csv` with all data from all categories, preserving the source metadata.

## Output

CSV files will be saved to the `data/` directory (or the directory specified in `OUTPUT_DIR`):

```
data/
├── extractants/
│   ├── DHOA.csv
│   ├── 10a.csv
│   └── ...
├── organic_diluents/
│   ├── avkerosene.csv
│   ├── benzene.csv
│   └── ...
└── metals/
    ├── Ce.csv
    ├── Dy.csv
    └── ...
```

### CSV Format

Each downloaded CSV will have two metadata columns added at the beginning:

| source_category | source_name | [original columns...] |
|-----------------|-------------|----------------------|
| Extractant      | DHOA        | ...                  |
| Organic Diluent | benzene     | ...                  |
| Metal           | Ce          | ...                  |

This makes it easy to combine all CSVs later while maintaining provenance of where each row came from.

## Development

**Format code:**
```bash
black .
```

**Lint code:**
```bash
ruff check .
```

**Type check:**
```bash
mypy src/
```

**Run tests:**
```bash
pytest
```

## Troubleshooting

### Authentication Issues

If authentication fails:
- Verify your credentials are correct
- Check if the SAFE website is accessible
- Ensure you're not being rate-limited

### Download Failures

If CSV downloads fail:
- The scraper will log which items failed
- Check the console output for error messages
- You can re-run the scraper to retry failed downloads

## Notes

- The scraper includes a 0.5 second delay between requests to be polite to the server
- All HTTP requests timeout after 30 seconds
- The scraper will retry failed requests up to 3 times
