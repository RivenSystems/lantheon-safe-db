#!/usr/bin/env python3
"""
Helper script to combine all downloaded CSVs into a single master file.

The source_category and source_name columns ensure you can trace
each row back to its original source.
"""

import sys
from pathlib import Path

import pandas as pd
from rich.console import Console

console = Console()


def combine_all_csvs(data_dir: Path = Path("data"), output_file: str = "combined_data.csv") -> None:
    """Combine all CSV files from all categories into one master CSV"""

    all_dataframes = []
    total_files = 0

    console.print(f"[yellow]Searching for CSV files in {data_dir}...[/yellow]\n")

    # Find all CSV files in all subdirectories
    for category_dir in data_dir.iterdir():
        if category_dir.is_dir():
            csv_files = list(category_dir.glob("*.csv"))

            if csv_files:
                console.print(f"[cyan]Found {len(csv_files)} files in {category_dir.name}/[/cyan]")

                for csv_file in csv_files:
                    try:
                        df = pd.read_csv(csv_file)
                        all_dataframes.append(df)
                        total_files += 1
                    except Exception as e:
                        console.print(f"[red]  ✗ Error reading {csv_file.name}: {e}[/red]")

    if not all_dataframes:
        console.print("[red]No CSV files found to combine![/red]")
        return

    console.print(f"\n[yellow]Combining {total_files} CSV files...[/yellow]")

    # Combine all dataframes
    combined_df = pd.concat(all_dataframes, ignore_index=True)

    # Save to output file
    output_path = data_dir / output_file
    combined_df.to_csv(output_path, index=False)

    console.print(f"\n[green]✓ Successfully combined {total_files} files[/green]")
    console.print(f"[green]✓ Total rows: {len(combined_df):,}[/green]")
    console.print(f"[green]✓ Saved to: {output_path.absolute()}[/green]\n")

    # Show sample of combined data
    console.print("[bold]Preview of combined data:[/bold]")
    console.print(combined_df.head(10).to_string())
    console.print("\n[dim]...[/dim]\n")


if __name__ == "__main__":
    data_directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    output_filename = sys.argv[2] if len(sys.argv) > 2 else "combined_data.csv"

    combine_all_csvs(data_directory, output_filename)
