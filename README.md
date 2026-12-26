# Azure Regulatory & Risk Intelligence

[![Test and evaluate](https://github.com/mkk1985/azure-ai-regulatory-risk-intelligence/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mkk1985/azure-ai-regulatory-risk-intelligence/actions/workflows/ci.yml)

A financial-services-oriented reference solution for triaging **fictional** regulatory changes, linking risk domains to exact source evidence, prioritizing review and recording a human decision. It demonstrates governed AI architecture without inventing obligations or executing real compliance actions.

## Run offline

```bash
python -m regintel
python -m unittest discover -s tests -v
python -m evals.run
```

## Controls

- Versioned synthetic sources and content digest validation against a trusted fixture registry.
- Evidence quotations with exact character offsets and source identity.
- Explicit prioritization; unmapped requirements require manual analysis.
- Reject unknown/tampered sources and common document-injection patterns.
- Require independent reviewers with appropriate roles; bind decisions to the exact reviewed version.
- Approval means **approved draft only**, never a compliance guarantee or an executed action.

Explore the [architecture](docs/architecture.md), [synthetic notices](fixtures/), [tests](tests/), [release evaluations](evals/), and [security policy](SECURITY.md). The Azure ingestion, summarization and workflow integrations are architecture patterns, not live deployed services. No real legal or regulatory obligations are represented.
