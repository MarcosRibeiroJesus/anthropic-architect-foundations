# JSON Schema and Data Normalization

Demonstrates invoice extraction, deterministic normalization, and JSON Schema Draft 2020-12 validation.

Files: `schema.json`, `prompt_rules.md`, `sample_input.json`, `normalization.py`, `main.py`, and `test_normalization.py`.

Run:

```bash
pip install -r requirements.txt
python main.py
python -m unittest -v
```

Missing/blank values become `null`; invalid non-empty values are rejected. JSON Schema validates structure; Python normalizes values. `FormatChecker` enables format assertions.
