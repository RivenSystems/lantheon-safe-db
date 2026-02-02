# SAFE Database: Validation Ligand Library

## Executive Summary

**You can validate Lantheon with 76 ligands from SAFE!**

- **41 ligands** with excellent REE coverage (8+ metals, 5+ REEs each)
- **35 ligands** for specialized tests (actinides, specific separations)
- **~15,000 total experiments** available for validation

---

## Recommended Validation Panel (Start Here)

### Phase 1: Proof of Concept (3 ligands)

| Ligand | Why | REEs | Total Metals | Experiments |
|--------|-----|------|--------------|-------------|
| **TODGA** | Gold standard, most data | 14 | 35 | 2,827 |
| **DHD2DGA** | ALL 15 lanthanides! | 15 | 15 | 216 |
| **NTAamide(C8)** | Different scaffold (not DGA) | 14 | 16 | 46 |

**Expected workload:** 3 ligands × 15 metals = **45 calculations**

---

### Phase 2: Comprehensive Test (10 ligands)

Add these 7 to complete the panel:

| # | Ligand | Key Feature | REEs | Experiments |
|---|--------|-------------|------|-------------|
| 4 | **TDdDGA** | Longer chains (C12 vs C8) | 14 | 368 |
| 5 | **T2EHDGA** | Branched alkyl chains | 14 | 157 |
| 6 | **DMDPDGA** | N-methylated | 14 | 127 |
| 7 | **p-TODGA-Syn** | Stereoisomer | 14 | 104 |
| 8 | **cMe2-TODGA** | Chiral centers | 14 | 48 |
| 9 | **DOODA (C12)** | Oxalamide (not DGA) | 14 | 208 |
| 10 | **TEDGA** | Short chains (C2) | 14 | 84 |

**Expected workload:** 10 ligands × 15 metals = **150 calculations**

---

### Phase 3: Full Benchmark (41 ligands)

Complete Tier 1 ligands - see `data/extractants/` for all SMILES structures

**Expected workload:** 41 ligands × 15 metals = **615 calculations**

---

## Structure-Activity Relationships You Can Test

### 1. Chain Length Effect
```
TEDGA (C2) → TBDGA (C4) → THDGA (C6) → TODGA (C8) → TDdDGA (C12)
```
**Question:** How does alkyl chain length affect REE selectivity?

### 2. Branching Effect
```
TODGA (linear) → T2EHDGA (branched) → TEHDGA (branched)
```
**Question:** Does branching improve extraction efficiency?

### 3. Stereochemistry
```
TODGA (achiral) → cMe2-TODGA (chiral-cis) → tMe2-TODGA (chiral-trans)
```
**Question:** Role of stereoisomers in metal binding?

### 4. Functional Group
```
TODGA (diglycolamide) → DOODA (oxalamide) → NTAamide (triamide)
```
**Question:** Which functional group gives best selectivity?

### 5. N-Substitution
```
TODGA → DMDPDGA (N-methylated) → MMTODGA (mono-methylated)
```
**Question:** Effect of N-alkylation on binding?

---

## Special Cases

### DHD2DGA: The Complete Lanthanide Series

**Unique feature:** Only ligand with data for ALL 15 lanthanides including Pm!

Metals: La, Ce, Pr, Nd, **Pm**, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu

**Use for:** Testing periodic trends across entire 4f series

---

### Actinide Separation Ligands

For Am/Eu separation (nuclear waste reprocessing):

| Ligand | Am data | Eu data | Am/Eu separation | Experiments |
|--------|---------|---------|------------------|-------------|
| TODGA | Yes | Yes | Moderate (SF~2) | 2,827 |
| TODGA+TBP | Yes | Yes | Enhanced | 188 |
| DEHiBA | Yes | No | High selectivity | 693 |

---

## Data Availability by Metal

### Lanthanides (4f elements)
All 14 stable lanthanides covered by 41+ ligands each

### Actinides (5f elements)
- **Excellent data:** Am (645 expts), Pu (107 expts), U (numerous)
- **Good data:** Cm, Th, Np, Cf
- **Use for:** Testing 4f/5f selectivity differences

### Other metals
- Ca, Sr, Ba (Group 2 - simulate ionic radius effects)
- Transition metals (Fe, Cr, etc. - test d-orbital effects)

---

## Computational Strategy

### Start Small, Scale Up

**Week 1-2: TODGA only**
- Run 15 metals with TODGA
- Compare to SAFE experimental ΔΔG
- Calculate R², RMSE, MAE
- **Decision point:** R² > 0.8? → Proceed

**Week 3-4: Add 2 more ligands**
- DHD2DGA + NTAamide(C8)
- Test if correlation holds across different scaffolds
- **Decision point:** Consistent R² > 0.8? → Scale up

**Month 2: Full panel (10 ligands)**
- Complete structure-activity studies
- Identify what your model predicts well/poorly
- Refine if needed

**Month 3+: Benchmark (41 ligands)**
- Create comprehensive validation dataset
- **Publication-ready:** "Computational Validation Against 41 Extractants"
- Predict new ligands for experimental testing

---

## Expected Validation Results

### Good Model (R² > 0.8)
✅ Predicts REE selectivity trends correctly
✅ Quantitative agreement within 1-2 kcal/mol
✅ Generalizes across different ligand scaffolds
→ **Ready for ligand design & screening**

### Excellent Model (R² > 0.9, RMSE < 1 kcal/mol)
✅ All of the above
✅ Predicts subtle stereochemical effects
✅ Accurate for both 4f and 5f elements
→ **Benchmark-quality, publish in J. Phys. Chem.**

### Needs Work (R² < 0.8)
⚠️ Captures trends but with systematic errors
⚠️ Works for some ligands but not others
→ **Identify failure modes, add missing physics**

---

## Scripts to Generate Validation Sets

### For any ligand:
```bash
python prepare_validation_set.py \
  --extractant TODGA \
  --output todga_test.csv
```

### For all Phase 1 ligands:
```bash
for ligand in TODGA DHD2DGA "NTAamide(C8)"; do
  python prepare_validation_set.py \
    --extractant "$ligand" \
    --output "${ligand}_test.csv"
done
```

### For chain length study:
```bash
for ligand in TEDGA TBDGA THDGA TODGA TDdDGA; do
  python prepare_validation_set.py \
    --extractant "$ligand" \
    --output "chain_length/${ligand}_test.csv"
done
```

---

## Publication Potential

### Conservative (10 ligands validated)
- **Target:** J. Chem. Inf. Model. or similar
- **Angle:** "Machine Learning Validation for REE Extraction"
- **Impact:** Establishes Lantheon as validated tool

### Aggressive (41 ligands validated)
- **Target:** J. Phys. Chem. A/B or Nature Comp. Sci.
- **Angle:** "Comprehensive Benchmark Dataset for f-Element Complexation"
- **Impact:** New benchmark standard for the field
- **Bonus:** Predict 10-20 new high-performance ligands for experimentalists

---

## Next Steps

1. **Extract SMILES** for Phase 1 ligands from `data/extractants/`
2. **Run 3 test calculations** (TODGA + La, Eu, Lu) to verify workflow
3. **Generate validation sets** for Phase 1 ligands (already done for TODGA)
4. **Batch run** Lantheon for Phase 1 (45 calculations)
5. **Analyze & iterate** based on results

---

## Files Reference

- `data/extractants/` - Individual extractant CSV files with SMILES
- `todga_validation_set.csv` - Pre-made TODGA test set (198 ΔΔG values)
- `prepare_validation_set.py` - Generate custom validation sets
- `VALIDATION_STRATEGY.md` - Detailed methodology explanation

---

**Bottom line:** You have enough data to validate Lantheon comprehensively. Start with 3 ligands, prove the concept, then scale to 10-41 ligands for a benchmark-quality study. 🚀
