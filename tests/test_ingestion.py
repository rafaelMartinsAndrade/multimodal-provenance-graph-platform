from pathlib import Path

from multimodal_provenance_graph_platform.ingestion import load_corpus


def test_load_corpus_reads_prepared_assets() -> None:
    corpus_path = Path(__file__).resolve().parents[1] / "sample_corpus"
    documents = load_corpus(corpus_path)

    assert len(documents) == 3
    assert {document.document_id for document in documents} == {
        "DOC-ENT-001",
        "DOC-GOV-001",
        "DOC-SCI-001",
    }

