# Tests

Run all tests:

```bash
python -m unittest discover -s tests
```

They cover sentence splitting (abbreviations, decimals), tokenisation, MTLD
behaviour, AUC with ties, each detector's basic sanity properties, the
calibration contract, and the integrity of the shipped dataset (balanced
training styles, disjoint train/audit topics, reproducible audit output).
