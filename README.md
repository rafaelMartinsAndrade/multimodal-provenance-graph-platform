# Multimodal Provenance Graph Platform

Research-style Python platform for ingesting scientific and enterprise documents, extracting evidence objects, and building provenance-aware graphs for grounded QA and contradiction analysis.

## Why this repository exists

Many portfolio AI projects stop at generic RAG. This repository pushes further into research-infrastructure territory:

- multimodal document objects, not only plain text chunks
- provenance graph across documents, sections, claims, tables, figures, entities, and citations
- grounded QA with traceable evidence packets
- contradiction surfacing between benchmark claims and deployment outcomes
- reproducible local evaluation with committed artifacts

## System capabilities

- Ingest prepared scientific and enterprise document assets from JSON
- Fallback ingest for `.txt`, `.md`, and `.pdf` sources
- Build typed provenance graph with citation and grounding edges
- Retrieve evidence-bearing claims for a query
- Detect contradiction candidates across documents
- Export graph JSON, evidence packets, verification report, and evaluation report

## Repository layout

```text
src/multimodal_provenance_graph_platform/   core package
sample_corpus/                              prepared multimodal corpus
artifacts/                                  committed graph and verification outputs
docs/                                       architecture and methodology notes
scripts/                                    reproducible artifact generation
tests/                                      unit and integration coverage
```

## Quickstart

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e .[dev]
python scripts/regenerate_artifacts.py
python -m pytest
```

## CLI examples

Build graph:

```bash
mpgp build-graph --corpus sample_corpus --output artifacts/demo_graph.json
```

Ask grounded question:

```bash
mpgp ask --graph artifacts/demo_graph.json --query "What happened to Model X false positive rate in Brazil subsidiary?" --packet-output artifacts/demo_evidence_packet.json
```

Run evaluation:

```bash
mpgp evaluate --graph artifacts/demo_graph.json --output artifacts/evaluation_report.json --verification-output artifacts/verification_report.md
```

## Method

1. Parse prepared document assets into typed records.
2. Preserve document structure as graph nodes and edges.
3. Retrieve claims by lexical match plus confidence weighting.
4. Detect contradiction pairs when same subject and predicate disagree across outcomes.
5. Export evidence packets so every answer stays inspectable.

## Current limitations

- PDF fallback extracts page text only, no native OCR or layout parser.
- Table and figure extraction from raw files is not automated yet, only prepared assets.
- Retrieval is symbolic and lexical, not embedding-based.
- Contradiction logic is rule-based, not full NLI.

## Portfolio note

This repo is designed to read like applied research infrastructure, not SaaS product code. It is appropriate for portfolio review, architecture interviews, and grounded-AI design discussions.
