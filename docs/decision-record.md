# Decision record: why Miqyas

## Context

The GitHub account audit found 36 repositories, with Python as the dominant language and a strong concentration around AI-agent governance, execution evidence, replay, MCP policy, and deterministic quality tooling. The account already contains projects such as `qafila`, `bidifence`, `changepilot`, `traceforge`, `runproof`, `tracesift`, and `impactweave`; creating another agent-governance control plane would add less portfolio signal than a genuinely different applied ML developer tool.

The account also has a strong engineering baseline: most active repositories expose tests, licenses, contribution guidance, and one or more GitHub workflows. The main opportunity is not another proof-of-concept but a flagship repository with a clear user problem, a non-agent domain, a small dependency surface, and an obvious path for community-owned fixtures and adapters.

## Competitive findings

AgentOps presents monitoring, cost tracking, integrations, and session replay for agents [1]. Phoenix provides a broad open-source platform for tracing, evaluation, datasets, experiments, prompt management, and MCP access [2]. Langfuse is a large open-source LLM engineering platform covering observability, prompt management, evaluations, datasets, and self-hosting [3]. These projects validate demand for trustworthy evaluation infrastructure, but competing with their platform breadth would be strategically unwise for this account.

Arabic OCR has established research resources, including KITAB-Bench with 8,809 samples across nine domains and 36 subdomains [4], and SARD, a large synthetic book-style dataset [5]. General OCR engines such as EasyOCR support Arabic among 80+ languages [6]. The gap is the engineering layer between an OCR producer and a merge gate: a deterministic, local, Arabic-aware regression harness that can compare any producer, preserve evidence, classify failure modes, and publish SARIF without requiring a hosted platform or model vendor.

## Scoring

The following 18 criteria were scored from 0 to 10: originality, technical depth, real-world value, developer value, open-source potential, GitHub appeal, portfolio value, recruiter appeal, scalability, maintainability, extensibility, documentation potential, testing potential, architecture quality, CI/CD potential, community potential, learning value, and long-term potential.

| Candidate | Total | Average | Decision |
| --- | ---: | ---: | --- |
| PatchHarbor — dependency change rehearsal | 165 | 9.17 | Rejected: too close to existing `changepilot`, `impactweave`, and `schemaflight` themes |
| **Miqyas — Arabic OCR quality and regression workbench** | **164** | **9.11** | **Selected: highest strategic differentiation and strong implementation surface** |
| AgentIncidentLab — causal agent incident replay | 159 | 8.83 | Rejected: repeats the account’s trace/replay/governance cluster |
| Qantara — RTL PDF accessibility conformance | 156 | 8.67 | Reserved as a possible future project |
| NLP Dataset Forge — Arabic dataset quality | 156 | 8.67 | Reserved as a possible Miqyas adapter or future project |

The one-point difference from PatchHarbor is not decisive in isolation. Miqyas wins the portfolio decision because it introduces Computer Vision/OCR infrastructure, directly leverages the account’s NLP and Arabic strengths, and avoids another repository whose primary story is agent or dependency governance.

## Consequences

Miqyas deliberately does not implement OCR recognition. It defines a canonical evaluation boundary: `id`, `reference`, and `prediction`. This keeps the core vendor-neutral, testable, and useful beside EasyOCR, PaddleOCR, Tesseract, Surya, VLM pipelines, or custom models. The MVP is intentionally small enough to be trusted: standard-library runtime, deterministic normalization, CER/WER, explainable tags, JSON/HTML/SARIF, and CI exit semantics.

The trade-off is that Miqyas does not yet provide layout-aware or table-aware evaluation. Those are future extensions with separate result schemas, so the meaning of the initial text metrics remains stable.

## References

[1]: https://github.com/agentops-ai/agentops "AgentOps repository"
[2]: https://github.com/Arize-ai/phoenix "Arize Phoenix repository"
[3]: https://github.com/langfuse/langfuse "Langfuse repository"
[4]: https://aclanthology.org/2025.findings-acl.1135/ "KITAB-Bench, Findings of ACL 2025"
[5]: https://arxiv.org/html/2505.24600v1 "SARD: A Large-Scale Synthetic Arabic OCR Dataset"
[6]: https://github.com/JaidedAI/EasyOCR "EasyOCR repository"
