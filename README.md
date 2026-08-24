# Miqyas

**Deterministic OCR quality gates for Arabic and RTL documents.**

Miqyas (مِقياس) turns OCR output into an engineering signal that can run locally or inside CI. It compares predictions with ground truth, applies an explicit Arabic-aware normalization policy, calculates character and word error rates, tags common failure modes, and emits machine-readable JSON, HTML, and SARIF reports.

## Why Miqyas exists

OCR libraries solve recognition. They do not, by themselves, answer whether a model, prompt, preprocessing change, or deployment is getting better without hiding regressions behind averages. Arabic adds practical complications: right-to-left display, combining marks, tatweel, Arabic-Indic digits, and unstable whitespace can make naive comparisons misleading.

Miqyas is deliberately **not another OCR engine** and does not require a hosted API, a database, or a model provider. It is a small, deterministic evaluation layer that fits beside EasyOCR, PaddleOCR, Tesseract, Surya, VLM pipelines, or a custom recognizer.

## Features

| Capability | What it provides |
| --- | --- |
| Arabic-aware normalization | NFKC, digit normalization, optional diacritic removal, tatweel removal, and whitespace stabilization |
| Transparent metrics | CER and WER with per-sample edit counts |
| Failure taxonomy | Segmentation, structural noise, digit normalization, and Arabic mismatch tags |
| CI quality gates | Per-sample thresholds and a non-zero exit code on regression |
| Portable evidence | JSON for pipelines, HTML for humans, and SARIF for GitHub code scanning |
| Zero runtime dependencies | Python standard library only; optional developer tools are isolated |

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
miqyas examples/arabic_samples.csv \
  --name arabic-regression \
  --cer-threshold 0.15 \
  --wer-threshold 0.50 \
  --json-out report.json \
  --html-out report.html \
  --sarif-out report.sarif
```

A CSV must contain `id`, `reference`, and `prediction` columns. JSON is also accepted as either an array of records or an object with a `samples` array.

```json
[
  {"id": "page-001", "reference": "مرحبا بالعالم", "prediction": "مرحبا بالعالم"}
]
```

For library use:

```python
from miqyas import evaluate

result = evaluate(
    "release-candidate",
    [{"id": "p1", "reference": "النص المرجعي", "prediction": "النص الناتج"}],
    threshold_cer=0.10,
)
print(result.mean_cer, result.pass_rate)
```

## CI example

```yaml
name: OCR quality
on: [push, pull_request]
jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install .
      - run: miqyas examples/arabic_samples.csv --cer-threshold 0.15 --sarif-out miqyas.sarif
      - if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: miqyas.sarif
```

## Design principles

Miqyas keeps policy visible. Normalization is configurable rather than silently “correcting” text; metrics are calculated per sample before aggregation; and reports preserve enough evidence to investigate a regression. The core has no network access and no model calls, which makes results reproducible in offline environments.

The current release is an MVP focused on text recognition quality. Layout and table metrics are intentionally separated from CER/WER so future adapters can add them without changing the meaning of the existing scores.

## Roadmap

The next milestones are a plugin protocol for model adapters, layout-aware metrics for bounding boxes and reading order, dataset manifests with content hashes, bootstrap confidence intervals, a compact TUI, and first-class adapters for common OCR JSON formats. Community contributions should begin with a fixture, a metric definition, and a reproducibility note.

## Development

```bash
pip install -e '.[dev]'
pytest -q
ruff check .
```

## License

MIT. See [LICENSE](LICENSE).
