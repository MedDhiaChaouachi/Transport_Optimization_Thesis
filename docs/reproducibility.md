# Reproducibility

## Environment

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Validate experiments

```powershell
python scripts/evaluate_experiments.py
python -m pytest tests -q
```

## Reproduce the original notebooks

Run notebooks 01–10 in numerical order after restoring the licensed MTD and missing generated arrays. The final routing experiment is notebook 09. Notebook 08 contains the dynamic graph integration. Do not replace the 100 OD pairs or rewrite existing result CSV files with synthetic examples.

## Missing from a clean clone

Raw or sequence dependencies referenced by notebooks must be verified. The repository state should document their licence, provenance, checksum, and restoration instructions before publication.
