# Architecture

## Pipeline

```text
prepared assets / text / pdf
        |
        v
 ingestion layer
        |
        v
 typed document records
        |
        v
 provenance graph builder
        |
        +--> graph export
        +--> grounded QA
        +--> contradiction scan
        +--> evidence packet export
        +--> evaluation harness
```

## Core objects

- `DocumentRecord`, root container for one scientific or enterprise document
- `SectionRecord`, preserves local context and evidence span attachment
- `ClaimRecord`, structured claim with subject, predicate, object, polarity, confidence
- `TableRecord`, summarized relational evidence
- `FigureRecord`, figure metadata and caption lineage
- `CitationRecord`, external or internal reference edge
- `ProvenanceGraph`, graph snapshot with typed nodes and edges plus original documents

## Graph relations

- `contains_section`
- `contains_claim`
- `contains_table`
- `contains_figure`
- `contains_citation`
- `mentions_entity`
- `section_has_claim`
- `section_has_table`
- `section_has_figure`
- `supported_by_citation`
- `grounded_by_table`
- `grounded_by_figure`
- `references_document`

## Reasoning layer

Grounded QA ranks claims by token overlap and confidence. Contradiction analysis groups claims by normalized subject and predicate, then flags conflicting polarity or conflicting objects. Evidence packets package answer text, supporting claims, contradiction pairs, citation ids, and provenance node ids.

## Enterprise and research fit

Scientific benchmark document captures claimed gains. Enterprise incident document captures field failure. Governance memo captures control thresholds. This mix creates realistic tension between lab evidence, deployment evidence, and policy evidence.
