# Using SAFE Database to Validate Lantheon Predictions

## The Big Picture

**Your Goal:** Predict which ligands bind better to which metals (ΔΔE calculations)

**The Challenge:** How do you know if your predictions are correct?

**The Solution:** Compare to experimental data from SAFE database

---

## What Each Dataset Measures

### SAFE Database (Experimental)
- **Measures:** Distribution ratios (D values)
  - D = [Metal]_organic / [Metal]_aqueous
  - How much metal extracts into the organic phase
- **Example:** D_Eu = 100 means 100x more Europium in organic vs aqueous

### Lantheon (Computational)
- **Computes:** Binding energies (E)
  - Energy of Metal-Ligand complex
  - Lower energy = stronger binding
- **Example:** E(Eu-TODGA) = -1500 kcal/mol

---

## The Connection: D Values ↔ Binding Energy

### Thermodynamic Relationship

```
D ∝ exp(-ΔG_extraction / RT)

where ΔG_extraction includes:
  1. Binding energy (what you compute!) ✓
  2. Solvation effects (hard to compute)
  3. Speciation (protonation, hydration)
  4. Entropy (conformational changes)
```

### Key Insight: Use RELATIVE Values!

**❌ Don't compare absolute values:**
- D_Eu = 100 ≠ E(Eu-TODGA) = -1500 kcal/mol
- Too many confounding factors!

**✓ DO compare relative trends:**
- ΔΔG = RT ln(D_Eu / D_La)  ←→  ΔΔE = E(Eu-TODGA) - E(La-TODGA)
- Most confounding factors cancel out!

---

## Step-by-Step Validation Strategy

### Step 1: Extract Experimental Selectivities from SAFE

**Goal:** Get D values for multiple metals with the SAME ligand and conditions

**Example Data (TODGA + REEs):**
```
Metal    D value    ΔΔG vs Eu
La       0.35      -1.88 kcal/mol
Ce       1.26      +0.94 kcal/mol
Eu       3.33       0.00 kcal/mol  (reference)
Gd       4.71      +0.25 kcal/mol
Dy      16.72      +0.97 kcal/mol
Er      27.68      +1.25 kcal/mol
```

**Calculation:**
```
ΔΔG(Er, Eu) = RT ln(D_Er / D_Eu)
            = 0.592 kcal/mol × ln(27.68 / 3.33)
            = 1.25 kcal/mol
```

**Interpretation:** Erbium binds TODGA ~1.25 kcal/mol more favorably than Europium

---

### Step 2: Run Lantheon Calculations

**Your Task:**
1. Build TODGA-Metal complexes for each metal (La, Ce, Eu, Gd, Dy, Er, etc.)
2. Optimize structures
3. Calculate binding energies E(M-TODGA)

**Example Results (hypothetical):**
```
Metal    E(M-TODGA)    ΔΔE vs Eu
La       -1498        -2.0 kcal/mol
Ce       -1499        -1.0 kcal/mol
Eu       -1500         0.0 kcal/mol  (reference)
Gd       -1500.5      +0.5 kcal/mol
Dy       -1501        +1.0 kcal/mol
Er       -1501.3      +1.3 kcal/mol
```

**Calculation:**
```
ΔΔE(Er, Eu) = E(Er-TODGA) - E(Eu-TODGA)
            = -1501.3 - (-1500)
            = +1.3 kcal/mol
```

---

### Step 3: Compare and Validate

**Create a correlation plot:**
```
x-axis: Experimental ΔΔG (from SAFE)
y-axis: Computational ΔΔE (from Lantheon)

Expected result:
- Linear correlation
- Slope ≈ 1.0 (if your model is perfect)
- R² > 0.8 (decent correlation)
```

**Example:**
```python
import matplotlib.pyplot as plt

# Experimental values
exp_ddg = [-1.88, 0.94, 0.00, 0.25, 0.97, 1.25]  # From SAFE
comp_dde = [-2.0, -1.0, 0.00, 0.5, 1.0, 1.3]     # From Lantheon

plt.scatter(exp_ddg, comp_dde)
plt.plot([-2, 2], [-2, 2], 'r--')  # Perfect correlation line
plt.xlabel('Experimental ΔΔG (kcal/mol)')
plt.ylabel('Computational ΔΔE (kcal/mol)')
```

**Metrics:**
- **R² > 0.8:** Good correlation - your model captures the trend!
- **Slope ≈ 1:** Your energy scale is accurate
- **RMSE < 1 kcal/mol:** Excellent quantitative accuracy

---

## Why This Works

### Assumptions That Make It Valid:

1. **Same ligand for all metals** ✓
   - TODGA binding mode is similar for all REEs

2. **Same experimental conditions** ✓
   - Same solvent, acid, temperature
   - Confounding factors (solvation, etc.) are similar

3. **Relative comparison** ✓
   - ΔΔG and ΔΔE, not absolute values
   - Systematic errors cancel out!

### What You're Testing:

✅ **Does your model correctly predict:**
- Which metals bind stronger? (trend)
- By how much? (magnitude)

❌ **You're NOT testing:**
- Absolute binding energies (too many factors)
- Extraction efficiency (depends on kinetics, etc.)

---

## Practical Workflow

### Using the SAFE Data

**File created:** `todga_validation_set.csv`

Contains:
- 198 experimental ΔΔG values
- Metals: La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu + actinides
- Multiple experimental conditions (different acid concentrations, etc.)

**How to use:**
```python
import pandas as pd

# Load validation set
df = pd.read_csv('todga_validation_set.csv')

# Get unique metals
metals = df['Metal'].unique()
print(f"Test Lantheon with these metals: {metals}")

# For each metal, run Lantheon and record ΔΔE
# Then compare to df['ΔΔG_kcal_mol']
```

---

## Example: Full Validation Pipeline

### 1. Run Lantheon for TODGA + REEs

```python
from lantheon.workflow import run_workflow

metals = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd',
          'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
ligand = 'TODGA'  # SMILES from SAFE data

energies = {}
for metal in metals:
    result = run_workflow(metal=metal, ligand=ligand)
    energies[metal] = result['binding_energy']
```

### 2. Calculate ΔΔE

```python
# Use Eu as reference
ref_energy = energies['Eu']

dde_computed = {}
for metal, energy in energies.items():
    dde_computed[metal] = energy - ref_energy
```

### 3. Load Experimental ΔΔG

```python
import pandas as pd

safe_data = pd.read_csv('todga_validation_set.csv')

# Average over multiple conditions if needed
dg_experimental = safe_data.groupby('Metal')['ΔΔG_kcal_mol'].mean()
```

### 4. Compare

```python
import matplotlib.pyplot as plt
from scipy.stats import pearsonr

# Match metals
metals_common = set(dde_computed.keys()) & set(dg_experimental.index)

exp = [dg_experimental[m] for m in metals_common]
comp = [dde_computed[m] for m in metals_common]

# Plot
plt.figure(figsize=(8, 6))
plt.scatter(exp, comp, s=100)
for m in metals_common:
    plt.annotate(m, (dg_experimental[m], dde_computed[m]))

plt.plot([-3, 3], [-3, 3], 'r--', label='Perfect correlation')
plt.xlabel('Experimental ΔΔG (kcal/mol)', fontsize=12)
plt.ylabel('Computational ΔΔE (kcal/mol)', fontsize=12)
plt.title('SAFE vs Lantheon: TODGA-REE Binding', fontsize=14)

# Calculate R²
r, p = pearsonr(exp, comp)
plt.text(0.1, 0.9, f'R² = {r**2:.3f}\np = {p:.2e}',
         transform=plt.gca().transAxes)

plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig('validation_plot.png', dpi=300)
```

---

## Interpreting Results

### Good Validation (R² > 0.8)
✅ **Your model works!** Use it to:
- Screen new ligands
- Predict selectivity for unstudied metals
- Guide experimental design

### Poor Validation (R² < 0.5)
⚠️ **Something's wrong:**
- Missing physics? (solvation, charge transfer, etc.)
- Wrong geometry? (coordination number, isomers)
- Method issues? (DFT functional, basis set)

### Systematic Bias (slope ≠ 1)
⚠️ **Energy scale is off:**
- Slope > 1: You're overestimating differences
- Slope < 1: You're underestimating differences
- Can sometimes be corrected with linear fitting

---

## Key Takeaways

1. **Don't compare D to E directly** - use ΔΔG vs ΔΔE

2. **Find systematic studies in SAFE**
   - Same ligand, multiple metals
   - Consistent conditions

3. **Experimental ΔΔG ≈ Computational ΔΔE**
   - When solvation/speciation effects are similar

4. **Focus on trends, not absolute values**
   - Ranking: La < Ce < Eu < Gd < Dy < Er?
   - Magnitude: 1-2 kcal/mol differences?

5. **Use correlation metrics**
   - R² for trend
   - RMSE/MAE for magnitude
   - Slope for energy scale

---

## Files and Scripts

**Created for you:**
- `todga_validation_set.csv` - Ready-to-use test set (198 ΔΔG values)
- `prepare_validation_set.py` - Generate custom test sets
- `data/extractants/TODGA.csv` - Full TODGA experimental data

**Next steps:**
1. Extract TODGA SMILES from SAFE data
2. Run Lantheon workflow for TODGA + each metal
3. Compare ΔΔE vs ΔΔG
4. Iterate and improve your model!
