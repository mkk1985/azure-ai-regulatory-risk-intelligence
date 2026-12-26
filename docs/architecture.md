# Regulatory intelligence architecture

```mermaid
flowchart LR
 S[Approved official source registry] --> I[Versioned ingestion]
 I --> H[Digest / source verification]
 H --> T[Evidence extraction and rule-based triage]
 T --> R{Independent review}
 R -->|Approve draft| D[Draft change ticket]
 R -->|Reject / changes| Q[Remediation queue]
 T --> A[Evidence and version audit]
 R --> A
```

This prototype uses explicitly fictional notices, precomputed checksums and deterministic keyword mappings. A checksum protects integrity against fixture modification, not authority; a real source registry must be administered, authenticated and authorized independently.

## Azure reference deployment

- Use Azure Container Apps jobs for authenticated retrieval of allowlisted official source feeds; store immutable originals in Blob Storage with provenance.
- Use Azure Document Intelligence for extraction, Azure AI Search for evidence retrieval and an Azure OpenAI/Foundry summarizer constrained to cited excerpts. Treat documents as untrusted; validate every citation to source, offsets and version.
- Track changes in PostgreSQL/Cosmos DB, use verified Entra roles and independent reviewers in an audited workflow. Approved drafts may become tickets only through separately authorized integrations; no automatic compliance determination or trading action.
- Use Key Vault/managed identity, private network connectivity and least privilege, role separation, retention policy, monitoring and incident response.
- Human compliance/legal SMEs decide applicability, jurisdiction, dates and interpretation. Real sources and classifications require validation; this prototype does not interpret any actual regulation.

| Threat | Control demonstrated | Residual risk |
|---|---|---|
| Altered or untrusted document | Exact content digest / allowlisted fictional issuer | Managed source authentication needed |
| Embedded instructions | Pattern rejection | Heuristics alone cannot stop every injection |
| Fabricated evidence | Exact source offsets | Production extraction must be validated |
| Unauthorized signoff | Reviewer role and separation of duties | Real identity verification and persistence needed |
| Stale approval | Revision/content fingerprint binding | Distributed transactional concurrency needed |
