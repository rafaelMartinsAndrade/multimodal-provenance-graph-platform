from __future__ import annotations

import json
from pathlib import Path

from multimodal_provenance_graph_platform.models import EvidencePacket, ProvenanceGraph
from multimodal_provenance_graph_platform.reasoning import detect_contradictions


def save_evidence_packet(packet: EvidencePacket, output_path: str | Path) -> Path:
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(packet.to_dict(), indent=2), encoding="utf-8")
    return destination


def write_verification_report(graph: ProvenanceGraph, output_path: str | Path) -> Path:
    contradictions = detect_contradictions(graph)
    lines = [
        "# Verification Report",
        "",
        f"- Documents: {len(graph.documents)}",
        f"- Nodes: {len(graph.nodes)}",
        f"- Edges: {len(graph.edges)}",
        f"- Contradictions: {len(contradictions)}",
        "",
        "## Contradiction Summary",
    ]

    if contradictions:
        for record in contradictions:
            lines.append(
                f"- {record.claim_a} vs {record.claim_b}: {record.reason}"
            )
    else:
        lines.append("- No contradictions detected.")

    lines.extend(
        [
            "",
            "## Coverage",
            "- Sample corpus mixes scientific, enterprise incident, and governance documents.",
            "- Graph preserves section, table, figure, citation, claim, and entity lineage.",
        ]
    )

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return destination

