from __future__ import annotations

import json
from pathlib import Path

from multimodal_provenance_graph_platform.models import EvaluationCase, EvaluationReport, ProvenanceGraph
from multimodal_provenance_graph_platform.reasoning import build_evidence_packet


DEFAULT_CASES = [
    EvaluationCase(
        case_id="EV-001",
        query="What happened to Model X false positive rate after deployment in Brazil subsidiary?",
        expected_claim_ids=["CLM-ENT-001"],
        expected_keywords=["14%", "Brazil subsidiary"],
    ),
    EvaluationCase(
        case_id="EV-002",
        query="Which governance control is mandatory if false positive rate exceeds 12%?",
        expected_claim_ids=["CLM-GOV-002"],
        expected_keywords=["human-only review", "12%"],
    ),
    EvaluationCase(
        case_id="EV-003",
        query="What evidence shows contradiction between benchmark and deployment outcomes?",
        expected_claim_ids=["CLM-SCI-001", "CLM-ENT-001"],
        expected_keywords=["9%", "14%"],
    ),
]


def evaluate_graph(graph: ProvenanceGraph, cases: list[EvaluationCase] | None = None) -> EvaluationReport:
    selected_cases = cases or DEFAULT_CASES
    results: list[dict[str, object]] = []
    hits = 0

    for case in selected_cases:
        packet = build_evidence_packet(graph, case.query, top_k=4)
        claim_hit = all(claim_id in packet.supporting_claim_ids for claim_id in case.expected_claim_ids)
        keyword_hit = all(keyword.lower() in packet.answer.lower() for keyword in case.expected_keywords)
        passed = claim_hit and keyword_hit
        if passed:
            hits += 1
        results.append(
            {
                "case_id": case.case_id,
                "query": case.query,
                "passed": passed,
                "supporting_claim_ids": packet.supporting_claim_ids,
                "answer": packet.answer,
            }
        )

    summary = {
        "passed": hits,
        "total": len(selected_cases),
        "pass_rate": round(hits / max(len(selected_cases), 1), 3),
    }
    return EvaluationReport(cases=results, summary=summary)


def save_evaluation_report(report: EvaluationReport, output_path: str | Path) -> Path:
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps({"cases": report.cases, "summary": report.summary}, indent=2), encoding="utf-8")
    return destination

