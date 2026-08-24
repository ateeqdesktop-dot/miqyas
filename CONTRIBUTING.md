# Contributing to Miqyas

Thank you for helping make OCR evaluation more reproducible. Before opening a pull request, run `pip install -e '.[dev]'`, `pytest -q`, and `ruff check .`.

A metric or normalization change should include a focused fixture that demonstrates the intended behavior, explain whether it changes historical scores, and update the documentation. Please do not add real personal documents to fixtures; use synthetic or clearly licensed samples.

For a new adapter, keep provider-specific parsing outside the core metric functions and emit the canonical `id`, `reference`, and `prediction` fields. Small focused pull requests are preferred over broad refactors.

By contributing, you agree that your contributions will be licensed under the MIT License.
