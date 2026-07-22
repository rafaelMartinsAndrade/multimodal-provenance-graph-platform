from __future__ import annotations

import re
from collections import defaultdict

from multimodal_provenance_graph_platform.models import (
    ClaimRecord,
    ContradictionRecord,
    DocumentRecord,
    EvidencePacket,
    ProvenanceGraph,
)


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_]+")


def tokenize(text: str) -> set[str]:
    return {token.lower() for token in TOKEN_PATTERN.findall(text)}


def iter_claims(graph: ProvenanceGraph) -> list[tuple[DocumentRecord, ClaimRecord]]:
    pairs: list[tuple[DocumentRecord, ClaimRecord]] = []
    for document in graph.documents:
        for claim in document.claims:
            pairs.append((document, claim))
    return pairs


def get_claim_lookup(graph: ProvenanceGraph) -> dict[str, tuple[DocumentRecord, ClaimRecord]]:
    return {claim.claim_id: (document, claim) for document, claim in iter_claims(graph)}


def retrieve_claims(graph: ProvenanceGraph, query: str, top_k: int = 5) -> list[tuple[DocumentRecord, ClaimRecord, float]]:
    query_tokens = tokenize(query)
    scored: list[tuple[DocumentRecord, ClaimRecord, float]] = []
    for document, claim in iter_claims(graph):
        claim_tokens = tokenize(" ".join([claim.text, claim.subject, claim.predicate, claim.object, document.title]))
        overlap = len(query_tokens & claim_tokens)
        if not overlap:
            continue
        score = overlap / max(len(query_tokens), 1)
        score += claim.confidence / 10
        if claim.subject.lower() in query.lower():
            score += 0.2
        scored.append((document, claim, round(score, 4)))
    scored.sort(key=lambda item: item[2], reverse=True)
    return scored[:top_k]


def detect_contradictions(graph: ProvenanceGraph) -> list[ContradictionRecord]:
    grouped: dict[tuple[str, str], list[ClaimRecord]] = defaultdict(list)
    contradictions: list[ContradictionRecord] = []

    for _, claim in iter_claims(graph):
        grouped[(claim.subject.lower(), claim.predicate.lower())].append(claim)

    for (subject, predicate), claims in grouped.items():
        for index, claim_a in enumerate(claims):
            for claim_b in claims[index + 1 :]:
                if claim_a.object == claim_b.object and claim_a.polarity == claim_b.polarity:
                    continue
                if claim_a.object != claim_b.object or claim_a.polarity != claim_b.polarity:
                    contradictions.append(
                        ContradictionRecord(
                            claim_a=claim_a.claim_id,
                            claim_b=claim_b.claim_id,
                            reason=(
                                f"Same subject/predicate, conflicting outcomes: "
                                f"{claim_a.object} ({claim_a.polarity}) vs {claim_b.object} ({claim_b.polarity})."
                            ),
                            shared_subject=subject,
                            shared_predicate=predicate,
                        )
                    )
    return contradictions


def build_evidence_packet(graph: ProvenanceGraph, query: str, top_k: int = 4) -> EvidencePacket:
    retrieved = retrieve_claims(graph, query, top_k=top_k)
    contradictions = detect_contradictions(graph)
    query_tokens = tokenize(query)
    claim_lookup = get_claim_lookup(graph)

    if {"contradiction", "conflict", "disagree"} & query_tokens and contradictions:
        boosted_claims: list[tuple[DocumentRecord, ClaimRecord, float]] = []
        for record in contradictions:
            for claim_id in (record.claim_a, record.claim_b):
                document, claim = claim_lookup[claim_id]
                boosted_claims.append((document, claim, 1.5))
        deduped: dict[str, tuple[DocumentRecord, ClaimRecord, float]] = {}
        for document, claim, score in [*boosted_claims, *retrieved]:
            deduped.setdefault(claim.claim_id, (document, claim, score))
        retrieved = list(deduped.values())[:top_k]

    contradiction_pairs = {
        tuple(sorted((record.claim_a, record.claim_b))): record
        for record in contradictions
    }

    supporting_claim_ids = [claim.claim_id for _, claim, _ in retrieved]
    related_contradictions = [
        pair for pair in contradiction_pairs if pair[0] in supporting_claim_ids or pair[1] in supporting_claim_ids
    ]

    evidence_nodes: set[str] = set()
    citations: set[str] = set()
    narrative: list[str] = []

    for document, claim, score in retrieved:
        evidence_nodes.update([document.document_id, claim.claim_id, claim.section_id, *claim.entity_ids])
        citations.update(claim.citation_ids)
        narrative.append(
            f"{claim.claim_id} from {document.document_id} scored {score:.2f}: {claim.text}"
        )

    if retrieved:
        answer = " ".join(claim.text for _, claim, _ in retrieved[:2])
    else:
        answer = "No grounded evidence found for query in current graph."

    return EvidencePacket(
        query=query,
        answer=answer,
        supporting_claim_ids=supporting_claim_ids,
        contradiction_ids=related_contradictions,
        evidence_nodes=sorted(evidence_nodes),
        citations=sorted(citations),
        narrative=narrative,
    )
