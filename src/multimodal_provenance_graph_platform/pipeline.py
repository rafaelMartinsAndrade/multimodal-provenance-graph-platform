from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from multimodal_provenance_graph_platform.graph import build_provenance_graph, save_graph
from multimodal_provenance_graph_platform.ingestion import load_corpus
from multimodal_provenance_graph_platform.models import ProvenanceGraph


def build_graph_from_corpus(corpus_path: str | Path) -> ProvenanceGraph:
    documents = load_corpus(corpus_path)
    metadata = {
        "generated_at": datetime.now(UTC).isoformat(),
        "document_count": len(documents),
        "builder": "multimodal-provenance-graph-platform",
    }
    return build_provenance_graph(documents, metadata)


def build_and_save_graph(corpus_path: str | Path, output_path: str | Path) -> ProvenanceGraph:
    graph = build_graph_from_corpus(corpus_path)
    save_graph(graph, output_path)
    return graph
