# Methodology

## Design goals

- Preserve evidence lineage beyond chunked text retrieval
- Support academic-style claim inspection and enterprise-style control analysis
- Keep local execution reproducible with minimal dependencies

## Ingestion assumptions

Prepared JSON assets simulate results of upstream multimodal extraction. They already contain section text, claims, tables, figures, and citations. Raw `.txt`, `.md`, and `.pdf` files are supported as fallback modes, but only prepared JSON exposes rich multimodal structure today.

## Contradiction strategy

Contradictions are modeled as disagreements between claims that share normalized subject and predicate but diverge on object or polarity. This is intentionally conservative and explainable. It favors auditability over maximal recall.

## Evaluation strategy

Evaluation uses three reproducible cases:

1. Deployment outcome lookup in Brazil subsidiary
2. Governance threshold and mandatory control lookup
3. Cross-document contradiction retrieval between benchmark and incident evidence

Each case validates both supporting claim ids and answer-text keywords. This keeps scoring transparent and easy to inspect during interviews or review.

## Extension path

- Replace lexical retrieval with embeddings and hybrid search
- Add OCR and layout parser for native PDF tables and figures
- Export graph into Neo4j or RDF backend
- Add evidence-level calibration and uncertainty propagation
