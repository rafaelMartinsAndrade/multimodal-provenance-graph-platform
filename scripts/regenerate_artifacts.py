from __future__ import annotations

from pathlib import Path

from multimodal_provenance_graph_platform.artifacts import save_evidence_packet, write_verification_report
from multimodal_provenance_graph_platform.evaluation import evaluate_graph, save_evaluation_report
from multimodal_provenance_graph_platform.graph import save_graph
from multimodal_provenance_graph_platform.pipeline import build_graph_from_corpus
from multimodal_provenance_graph_platform.reasoning import build_evidence_packet


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    corpus_dir = repo_root / "sample_corpus"
    artifacts_dir = repo_root / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    graph = build_graph_from_corpus(corpus_dir)
    save_graph(graph, artifacts_dir / "demo_graph.json")

    packet = build_evidence_packet(
        graph,
        "What contradiction exists between benchmark and deployment false positive rate outcomes for Model X?",
    )
    save_evidence_packet(packet, artifacts_dir / "demo_evidence_packet.json")

    report = evaluate_graph(graph)
    save_evaluation_report(report, artifacts_dir / "evaluation_report.json")
    write_verification_report(graph, artifacts_dir / "verification_report.md")


if __name__ == "__main__":
    main()

