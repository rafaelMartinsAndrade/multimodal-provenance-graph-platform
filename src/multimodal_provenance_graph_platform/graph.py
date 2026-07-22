from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from multimodal_provenance_graph_platform.ingestion import document_from_payload
from multimodal_provenance_graph_platform.models import (
    DocumentRecord,
    GraphEdge,
    GraphNode,
    ProvenanceGraph,
)


def build_provenance_graph(documents: Iterable[DocumentRecord], build_metadata: dict[str, object] | None = None) -> ProvenanceGraph:
    graph = ProvenanceGraph(build_metadata=build_metadata or {})
    seen_nodes: set[str] = set()
    seen_edges: set[tuple[str, str, str]] = set()

    def add_node(node_id: str, node_type: str, label: str, **properties: object) -> None:
        if node_id in seen_nodes:
            return
        graph.nodes.append(GraphNode(node_id=node_id, node_type=node_type, label=label, properties=properties))
        seen_nodes.add(node_id)

    def add_edge(source: str, target: str, relation: str, **properties: object) -> None:
        edge_key = (source, target, relation)
        if edge_key in seen_edges:
            return
        graph.edges.append(GraphEdge(source=source, target=target, relation=relation, properties=properties))
        seen_edges.add(edge_key)

    document_list = list(documents)
    target_document_ids = {document.document_id for document in document_list}

    for document in document_list:
        graph.documents.append(document)
        add_node(
            document.document_id,
            "document",
            document.title,
            genre=document.genre,
            published_at=document.published_at,
            source_uri=document.source_uri,
        )

        for section in document.sections:
            add_node(section.section_id, "section", section.heading, text=section.text)
            add_edge(document.document_id, section.section_id, "contains_section")

        for entity in document.entities:
            add_node(entity.entity_id, "entity", entity.name, entity_type=entity.entity_type, aliases=entity.aliases)
            add_edge(document.document_id, entity.entity_id, "mentions_entity")

        for citation in document.citations:
            add_node(
                citation.citation_id,
                "citation",
                citation.raw_text,
                citation_type=citation.citation_type,
                target_document_id=citation.target_document_id,
            )
            add_edge(document.document_id, citation.citation_id, "contains_citation")
            if citation.target_document_id and citation.target_document_id in target_document_ids:
                add_edge(citation.citation_id, citation.target_document_id, "references_document")

        for table in document.tables:
            add_node(table.table_id, "table", table.title, summary=table.summary, rows=table.rows)
            add_edge(document.document_id, table.table_id, "contains_table")
            add_edge(table.section_id, table.table_id, "section_has_table")

        for figure in document.figures:
            add_node(figure.figure_id, "figure", figure.title, caption=figure.caption, metadata=figure.metadata)
            add_edge(document.document_id, figure.figure_id, "contains_figure")
            add_edge(figure.section_id, figure.figure_id, "section_has_figure")

        for claim in document.claims:
            add_node(
                claim.claim_id,
                "claim",
                claim.text,
                subject=claim.subject,
                predicate=claim.predicate,
                object=claim.object,
                polarity=claim.polarity,
                confidence=claim.confidence,
                qualifiers=claim.qualifiers,
            )
            add_edge(document.document_id, claim.claim_id, "contains_claim")
            add_edge(claim.section_id, claim.claim_id, "section_has_claim")

            for entity_id in claim.entity_ids:
                add_edge(claim.claim_id, entity_id, "mentions_entity")

            for citation_id in claim.citation_ids:
                add_edge(claim.claim_id, citation_id, "supported_by_citation")

            for table in document.tables:
                if table.section_id == claim.section_id:
                    add_edge(claim.claim_id, table.table_id, "grounded_by_table")

            for figure in document.figures:
                if figure.section_id == claim.section_id:
                    add_edge(claim.claim_id, figure.figure_id, "grounded_by_figure")

    return graph


def save_graph(graph: ProvenanceGraph, output_path: str | Path) -> Path:
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(graph.to_dict(), indent=2), encoding="utf-8")
    return destination


def load_graph(graph_path: str | Path) -> ProvenanceGraph:
    payload = json.loads(Path(graph_path).read_text(encoding="utf-8"))
    return ProvenanceGraph(
        nodes=[GraphNode(**node) for node in payload.get("nodes", [])],
        edges=[GraphEdge(**edge) for edge in payload.get("edges", [])],
        documents=[document_from_payload(document) for document in payload.get("documents", [])],
        build_metadata=payload.get("build_metadata", {}),
    )
