from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class SectionRecord:
    section_id: str
    heading: str
    text: str


@dataclass(slots=True)
class EntityRecord:
    entity_id: str
    name: str
    entity_type: str
    aliases: list[str] = field(default_factory=list)


@dataclass(slots=True)
class CitationRecord:
    citation_id: str
    raw_text: str
    target_document_id: str | None = None
    citation_type: str = "external_reference"


@dataclass(slots=True)
class ClaimRecord:
    claim_id: str
    section_id: str
    text: str
    subject: str
    predicate: str
    object: str
    polarity: str
    confidence: float
    evidence_span: str
    entity_ids: list[str] = field(default_factory=list)
    citation_ids: list[str] = field(default_factory=list)
    qualifiers: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class TableRecord:
    table_id: str
    section_id: str
    title: str
    summary: str
    rows: list[dict[str, Any]] = field(default_factory=list)


@dataclass(slots=True)
class FigureRecord:
    figure_id: str
    section_id: str
    title: str
    caption: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class DocumentRecord:
    document_id: str
    title: str
    genre: str
    source_uri: str
    published_at: str
    authors: list[str]
    sections: list[SectionRecord] = field(default_factory=list)
    entities: list[EntityRecord] = field(default_factory=list)
    claims: list[ClaimRecord] = field(default_factory=list)
    tables: list[TableRecord] = field(default_factory=list)
    figures: list[FigureRecord] = field(default_factory=list)
    citations: list[CitationRecord] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class GraphNode:
    node_id: str
    node_type: str
    label: str
    properties: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class GraphEdge:
    source: str
    target: str
    relation: str
    properties: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ProvenanceGraph:
    nodes: list[GraphNode] = field(default_factory=list)
    edges: list[GraphEdge] = field(default_factory=list)
    documents: list[DocumentRecord] = field(default_factory=list)
    build_metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": [asdict(node) for node in self.nodes],
            "edges": [asdict(edge) for edge in self.edges],
            "documents": [document.to_dict() for document in self.documents],
            "build_metadata": self.build_metadata,
        }


@dataclass(slots=True)
class ContradictionRecord:
    claim_a: str
    claim_b: str
    reason: str
    shared_subject: str
    shared_predicate: str


@dataclass(slots=True)
class EvidencePacket:
    query: str
    answer: str
    supporting_claim_ids: list[str]
    contradiction_ids: list[tuple[str, str]]
    evidence_nodes: list[str]
    citations: list[str]
    narrative: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class EvaluationCase:
    case_id: str
    query: str
    expected_claim_ids: list[str]
    expected_keywords: list[str]


@dataclass(slots=True)
class EvaluationReport:
    cases: list[dict[str, Any]]
    summary: dict[str, Any]

