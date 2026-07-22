import json
from pathlib import Path

from multimodal_provenance_graph_platform.evaluation import evaluate_graph
from multimodal_provenance_graph_platform.pipeline import build_and_save_graph
from multimodal_provenance_graph_platform.reasoning import build_evidence_packet


def test_end_to_end_graph_pipeline(tmp_path: Path) -> None:
    corpus_path = Path(__file__).resolve().parents[1] / "sample_corpus"
    output_path = tmp_path / "graph.json"

    graph = build_and_save_graph(corpus_path, output_path)
    packet = build_evidence_packet(
        graph,
        "What contradiction exists between benchmark and deployment false positive rate outcomes for Model X?",
    )
    report = evaluate_graph(graph)

    payload = json.loads(output_path.read_text(encoding="utf-8"))

    assert payload["build_metadata"]["document_count"] == 3
    assert any(node["node_type"] == "claim" for node in payload["nodes"])
    assert {"CLM-SCI-001", "CLM-ENT-001"}.issubset(packet.supporting_claim_ids)
    assert report.summary["passed"] == report.summary["total"]
