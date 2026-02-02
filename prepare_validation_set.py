#!/usr/bin/env python3
"""
Prepare SAFE database validation sets for Lantheon ΔΔE predictions.

This script extracts experimental D values from SAFE and converts them to
ΔΔG values for comparison with computational ΔΔE predictions.

Usage:
    python prepare_validation_set.py --extractant TODGA --output todga_test_set.csv
"""

import argparse
import pandas as pd
import numpy as np
from pathlib import Path


# Define element series
LANTHANIDES = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd',
               'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
ACTINIDES = ['Ac', 'Th', 'Pa', 'U', 'Np', 'Pu', 'Am', 'Cm', 'Bk', 'Cf']


def load_safe_data(data_file: str = "data/combined_data.csv") -> pd.DataFrame:
    """Load the combined SAFE database."""
    df = pd.read_csv(data_file)
    return df


def extract_d_values(
    df: pd.DataFrame,
    extractant: str,
    acid: str = None,
    solvent: str = None,
    min_metals: int = 4
) -> pd.DataFrame:
    """
    Extract distribution ratios for a specific extractant.

    Args:
        df: SAFE database DataFrame
        extractant: Extractant name (e.g., 'TODGA')
        acid: Acid name (optional filter)
        solvent: Solvent name (optional filter)
        min_metals: Minimum number of metals required

    Returns:
        DataFrame with columns: Metal_Name, D_value, conditions_id, etc.
    """
    # Filter for extractant data with D values
    filtered = df[
        (df['source_category'] == 'Extractant') &
        (df['Extractant_Name'] == extractant) &
        (df['obsDvalues'] == 'Distribution Ratio') &
        (df['obsDvaluesValue'].notna()) &
        (df['Metal_Name'].notna())
    ].copy()

    # Apply optional filters
    if acid:
        filtered = filtered[filtered['Acid_Name'] == acid]
    if solvent:
        filtered = filtered[filtered['Solvent_Name'] == solvent]

    # Convert D values to numeric
    filtered['D_value'] = pd.to_numeric(filtered['obsDvaluesValue'], errors='coerce')
    filtered = filtered[filtered['D_value'] > 0]  # Remove non-positive values

    # Create condition ID for grouping
    filtered['conditions_id'] = (
        filtered['Acid_Name'].fillna('') + '_' +
        filtered['Acid_Concentration_M'].fillna('').astype(str) + '_' +
        filtered['Solvent_Name'].fillna('') + '_' +
        filtered['Extractant_Concentration_M'].fillna('').astype(str)
    )

    # Find conditions with good metal coverage
    condition_coverage = filtered.groupby('conditions_id')['Metal_Name'].nunique()
    good_conditions = condition_coverage[condition_coverage >= min_metals].index

    filtered = filtered[filtered['conditions_id'].isin(good_conditions)]

    return filtered


def calculate_ddg(
    df: pd.DataFrame,
    reference_metal: str = 'Eu',
    temperature: float = 298.15
) -> pd.DataFrame:
    """
    Calculate ΔΔG values relative to a reference metal.

    ΔΔG(M, ref) = RT ln(D_M / D_ref)

    Args:
        df: DataFrame with D values
        reference_metal: Reference metal for ΔΔG calculation
        temperature: Temperature in Kelvin

    Returns:
        DataFrame with ΔΔG column added
    """
    R = 1.987e-3  # kcal/(mol·K)
    RT = R * temperature  # kcal/mol

    results = []

    for conditions_id, group in df.groupby('conditions_id'):
        # Average D values for each metal
        metal_d = group.groupby('Metal_Name')['D_value'].mean()

        # Skip if reference metal not present
        if reference_metal not in metal_d.index:
            continue

        ref_d = metal_d[reference_metal]

        for metal, d_value in metal_d.items():
            ddg = RT * np.log(d_value / ref_d)

            results.append({
                'Metal': metal,
                'D_value': d_value,
                'D_ref': ref_d,
                'Reference_Metal': reference_metal,
                'ΔΔG_kcal_mol': ddg,
                'log10_D_ratio': np.log10(d_value / ref_d),
                'conditions_id': conditions_id,
                'N_observations': len(group[group['Metal_Name'] == metal])
            })

    return pd.DataFrame(results)


def create_validation_set(
    extractant: str,
    acid: str = 'HNO3',
    solvent: str = 'n-Dodecane',
    reference_metal: str = 'Eu',
    data_file: str = "data/combined_data.csv",
    output_file: str = None
) -> pd.DataFrame:
    """
    Create a complete validation set for Lantheon.

    Args:
        extractant: Extractant name
        acid: Acid name
        solvent: Solvent name
        reference_metal: Reference metal for ΔΔG
        data_file: Path to combined SAFE data
        output_file: Path to save CSV (optional)

    Returns:
        Validation set DataFrame
    """
    print(f"Creating validation set for {extractant}...")

    # Load data
    df = load_safe_data(data_file)

    # Extract D values
    d_data = extract_d_values(df, extractant, acid=acid, solvent=solvent)

    if len(d_data) == 0:
        print("No data found with specified criteria!")
        return None

    print(f"Found {len(d_data)} experiments")
    print(f"Metals covered: {d_data['Metal_Name'].nunique()}")

    # Calculate ΔΔG
    validation_set = calculate_ddg(d_data, reference_metal=reference_metal)

    if validation_set is None or len(validation_set) == 0:
        print(f"Could not create validation set (reference metal {reference_metal} not found)")
        return None

    # Sort by metal series order
    def metal_sort_key(metal):
        if metal in LANTHANIDES:
            return (0, LANTHANIDES.index(metal))
        elif metal in ACTINIDES:
            return (1, ACTINIDES.index(metal))
        else:
            return (2, metal)

    validation_set = validation_set.sort_values(
        'Metal', key=lambda x: x.map(metal_sort_key)
    )

    # Save if requested
    if output_file:
        validation_set.to_csv(output_file, index=False)
        print(f"\nSaved validation set to {output_file}")

    # Print summary
    print(f"\nValidation Set Summary:")
    print(f"  Reference metal: {reference_metal}")
    print(f"  Metals: {len(validation_set)}")
    print(f"  ΔΔG range: {validation_set['ΔΔG_kcal_mol'].min():.2f} to {validation_set['ΔΔG_kcal_mol'].max():.2f} kcal/mol")

    print("\nMetal    ΔΔG (kcal/mol)   log10(D/D_ref)   Lantheon_ΔΔE")
    print("-" * 65)
    for _, row in validation_set.iterrows():
        print(f"{row['Metal']:4}   {row['ΔΔG_kcal_mol']:14.2f}   {row['log10_D_ratio']:14.2f}     <compute>")

    return validation_set


def main():
    parser = argparse.ArgumentParser(
        description="Prepare SAFE validation sets for Lantheon"
    )
    parser.add_argument(
        '--extractant',
        default='TODGA',
        help='Extractant name (default: TODGA)'
    )
    parser.add_argument(
        '--acid',
        default='HNO3',
        help='Acid name (default: HNO3)'
    )
    parser.add_argument(
        '--solvent',
        default='n-Dodecane',
        help='Solvent name (default: n-Dodecane)'
    )
    parser.add_argument(
        '--reference',
        default='Eu',
        help='Reference metal for ΔΔG (default: Eu)'
    )
    parser.add_argument(
        '--output',
        help='Output CSV file path'
    )
    parser.add_argument(
        '--data',
        default='data/combined_data.csv',
        help='Path to combined SAFE data'
    )

    args = parser.parse_args()

    # Create validation set
    validation_set = create_validation_set(
        extractant=args.extractant,
        acid=args.acid,
        solvent=args.solvent,
        reference_metal=args.reference,
        data_file=args.data,
        output_file=args.output
    )

    if validation_set is not None:
        print("\n✓ Validation set created successfully!")
        print(f"\nNext steps:")
        print(f"1. Run Lantheon for {args.extractant} + each metal above")
        print(f"2. Calculate ΔΔE(Metal, {args.reference})")
        print(f"3. Plot experimental ΔΔG vs computational ΔΔE")
        print(f"4. Assess correlation (R², RMSE, MAE)")


if __name__ == "__main__":
    main()
