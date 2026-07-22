from pathlib import Path

from multimodal_provenance_graph_platform.pipeline import build_graph_from_corpus
from multimodal_provenance_graph_platform.reasoning import build_evidence_packet, detect_contradictions


def test_detect_contradictions_finds_benchmark_vs_deployment_conflict() -> None:
    graph = build_graph_from_corpus(Path(__file__).resolve().parents[1] / "sample_corpus")
    contradictions = detect_contradictions(graph)

    assert any(
        (record.claim_a == "CLM-SCI-001" and record.claim_b == "CLM-ENT-001")
        or (record.claim_a == "CLM-ENT-001" and record.claim_b == "CLM-SCI-001")
        for record in contradictions
    )


def test_evidence_packet_surfaces_governance_control() -> None:
    graph = build_graph_from_corpus(Path(__file__).resolve().parents[1] / "sample_corpus")
    packet = build_evidence_packet(
        graph,
        "Which governance control is mandatory if false positive rate exceeds 12%?",
    )

    assert "CLM-GOV-002" in packet.supporting_claim_ids
    assert "human-only review" in packet.answer.lower()

