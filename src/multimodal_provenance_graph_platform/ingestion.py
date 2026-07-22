from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from multimodal_provenance_graph_platform.models import (
    CitationRecord,
    ClaimRecord,
    DocumentRecord,
    EntityRecord,
    FigureRecord,
    SectionRecord,
    TableRecord,
)


SUPPORTED_PREPARED_SUFFIXES = {".json", ".txt", ".md", ".pdf"}


def load_corpus(corpus_path: str | Path) -> list[DocumentRecord]:
    root = Path(corpus_path)
    if not root.exists():
        raise FileNotFoundError(f"Corpus path not found: {root}")

    if root.is_file():
        return [load_document(root)]

    documents = [load_document(path) for path in sorted(root.iterdir()) if path.suffix.lower() in SUPPORTED_PREPARED_SUFFIXES]
    if not documents:
        raise ValueError(f"No supported documents found in {root}")
    return documents


def load_document(path: str | Path) -> DocumentRecord:
    source_path = Path(path)
    suffix = source_path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(source_path.read_text(encoding="utf-8"))
        return document_from_payload(payload)
    if suffix in {".txt", ".md"}:
        return document_from_text(source_path)
    if suffix == ".pdf":
        return document_from_pdf(source_path)
    raise ValueError(f"Unsupported document type: {source_path}")


def document_from_payload(payload: dict[str, Any]) -> DocumentRecord:
    return DocumentRecord(
        document_id=payload["document_id"],
        title=payload["title"],
        genre=payload["genre"],
        source_uri=payload["source_uri"],
        published_at=payload["published_at"],
        authors=payload.get("authors", []),
        sections=[SectionRecord(**item) for item in payload.get("sections", [])],
        entities=[EntityRecord(**item) for item in payload.get("entities", [])],
        claims=[ClaimRecord(**item) for item in payload.get("claims", [])],
        tables=[TableRecord(**item) for item in payload.get("tables", [])],
        figures=[FigureRecord(**item) for item in payload.get("figures", [])],
        citations=[CitationRecord(**item) for item in payload.get("citations", [])],
        metadata=payload.get("metadata", {}),
    )


def document_from_text(path: Path) -> DocumentRecord:
    content = path.read_text(encoding="utf-8")
    sections: list[SectionRecord] = []
    current_heading = "Body"
    buffer: list[str] = []

    def flush(index: int) -> None:
        if not buffer:
            return
        sections.append(
            SectionRecord(
                section_id=f"{path.stem.upper()}:S{index}",
                heading=current_heading,
                text="\n".join(buffer).strip(),
            )
        )

    section_index = 1
    for line in content.splitlines():
        if line.startswith("#"):
            flush(section_index)
            section_index += 1
            buffer.clear()
            current_heading = line.lstrip("# ").strip() or f"Section {section_index}"
            continue
        buffer.append(line)
    flush(section_index)

    return DocumentRecord(
        document_id=path.stem.upper(),
        title=path.stem.replace("_", " ").title(),
        genre="raw_text",
        source_uri=str(path),
        published_at="unknown",
        authors=[],
        sections=sections,
        metadata={"prepared_asset": False, "parser": "text-fallback"},
    )


def document_from_pdf(path: Path) -> DocumentRecord:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "PDF ingestion needs optional dependency `pypdf`. Install with `pip install pypdf` or use prepared JSON assets."
        ) from exc

    reader = PdfReader(str(path))
    extracted_pages = [page.extract_text() or "" for page in reader.pages]
    sections = [
        SectionRecord(
            section_id=f"{path.stem.upper()}:S{i + 1}",
            heading=f"Page {i + 1}",
            text=text.strip(),
        )
        for i, text in enumerate(extracted_pages)
        if text.strip()
    ]

    return DocumentRecord(
        document_id=path.stem.upper(),
        title=path.stem.replace("_", " ").title(),
        genre="pdf",
        source_uri=str(path),
        published_at="unknown",
        authors=[],
        sections=sections,
        metadata={"prepared_asset": False, "parser": "pdf-fallback", "page_count": len(reader.pages)},
    )

