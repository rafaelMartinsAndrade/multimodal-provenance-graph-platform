from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from multimodal_provenance_graph_platform.artifacts import save_evidence_packet, write_verification_report
from multimodal_provenance_graph_platform.evaluation import evaluate_graph, save_evaluation_report
from multimodal_provenance_graph_platform.graph import load_graph
from multimodal_provenance_graph_platform.pipeline import build_and_save_graph
from multimodal_provenance_graph_platform.reasoning import build_evidence_packet, detect_contradictions


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Multimodal provenance graph platform CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build-graph", help="Build provenance graph from corpus")
    build_parser.add_argument("--corpus", required=True)
    build_parser.add_argument("--output", required=True)

    ask_parser = subparsers.add_parser("ask", help="Run grounded question answering on graph")
    ask_parser.add_argument("--graph", required=True)
    ask_parser.add_argument("--query", required=True)
    ask_parser.add_argument("--packet-output")

    contradiction_parser = subparsers.add_parser("contradictions", help="List contradiction candidates")
    contradiction_parser.add_argument("--graph", required=True)

    verify_parser = subparsers.add_parser("verify", help="Write verification report")
    verify_parser.add_argument("--graph", required=True)
    verify_parser.add_argument("--output", required=True)

    evaluation_parser = subparsers.add_parser("evaluate", help="Run reproducible evaluation cases")
    evaluation_parser.add_argument("--graph", required=True)
    evaluation_parser.add_argument("--output", required=True)
    evaluation_parser.add_argument("--verification-output")

    return parser


def command_build_graph(args: argparse.Namespace) -> int:
    graph = build_and_save_graph(args.corpus, args.output)
    print(json.dumps({"nodes": len(graph.nodes), "edges": len(graph.edges), "documents": len(graph.documents)}, indent=2))
    return 0


def command_ask(args: argparse.Namespace) -> int:
    graph = load_graph(args.graph)
    packet = build_evidence_packet(graph, args.query)
    if args.packet_output:
        save_evidence_packet(packet, args.packet_output)
    print(json.dumps(packet.to_dict(), indent=2))
    return 0


def command_contradictions(args: argparse.Namespace) -> int:
    graph = load_graph(args.graph)
    records = [asdict(record) for record in detect_contradictions(graph)]
    print(json.dumps(records, indent=2))
    return 0


def command_verify(args: argparse.Namespace) -> int:
    graph = load_graph(args.graph)
    report_path = write_verification_report(graph, args.output)
    print(json.dumps({"verification_report": str(report_path)}, indent=2))
    return 0


def command_evaluate(args: argparse.Namespace) -> int:
    graph = load_graph(args.graph)
    report = evaluate_graph(graph)
    save_evaluation_report(report, args.output)
    if args.verification_output:
        write_verification_report(graph, args.verification_output)
    print(json.dumps({"summary": report.summary, "output": str(Path(args.output))}, indent=2))
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    command = {
        "build-graph": command_build_graph,
        "ask": command_ask,
        "contradictions": command_contradictions,
        "verify": command_verify,
        "evaluate": command_evaluate,
    }[args.command]
    return command(args)


if __name__ == "__main__":
    raise SystemExit(main())
