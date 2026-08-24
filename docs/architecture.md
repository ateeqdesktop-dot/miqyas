# Architecture

## Product boundary

Miqyas is an offline-first evaluation boundary between an OCR producer and an engineering workflow. It does not perform recognition, fetch models, or persist data remotely.

```text
CSV/JSON fixture
      |
      v
  Loader ----> Arabic normalization policy
      |                         |
      +-------------------------+
                                v
                       CER/WER + error tags
                                |
                 +--------------+--------------+
                 v              v              v
              JSON           HTML           SARIF
                                |
                                v
                         CI exit status
```

## Core components

`core.py` contains the pure functions and immutable result objects. `reporting.py` handles boundary formats only: CSV/JSON input and JSON/HTML/SARIF output. `cli.py` maps command-line policy to those primitives and returns status `0` only when every sample satisfies the configured thresholds.

This split keeps the computational kernel independently testable and makes future adapters additive. A model adapter should produce the canonical `{id, reference, prediction}` record; it should not alter metric semantics.

## Error flow

Malformed input fails fast through the standard library parser. A missing threshold means “measure only”; a configured threshold turns the result into a quality gate. Empty references are treated as one-character denominators to avoid division by zero, while preserving the raw edit count in the result. SARIF contains only failed samples, so large suites remain useful in code scanning interfaces.

## Security and privacy

Miqyas is local-only by design. It does not read credentials, execute predictions, or send document text over the network. CI users should still treat generated HTML/JSON/SARIF as potentially sensitive because OCR fixtures may contain personal data. The project should add documented redaction helpers before accepting real production samples.

## Performance strategy

The MVP uses dynamic-programming edit distance with O(n·m) time and O(n·m) memory per sample. This is appropriate for OCR lines and short fields. Page-level documents should be chunked by an adapter in a future release; a streaming distance implementation can then reduce memory without changing the public result schema.

## Extensibility

Future releases can add:

1. Layout and reading-order metrics behind a separate `LayoutResult` schema.
2. Dataset manifests with hashes and split metadata.
3. Confidence intervals and paired-regression comparisons.
4. Adapters for ALTO, PAGE XML, hOCR, and common OCR JSON formats.
5. A plugin entry-point group without making any adapter a runtime dependency.
