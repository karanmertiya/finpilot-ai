import os
import subprocess
import sys

import pytest

from backend.app.services.document_service import DocumentService, LocalEmbeddingEngine


def test_local_embeddings_are_stable_across_processes():
    code = (
        "from backend.app.services.document_service import LocalEmbeddingEngine; "
        "print(LocalEmbeddingEngine.get_embedding('loan interest rate'))"
    )
    outputs = [
        subprocess.check_output(
            [sys.executable, "-c", code],
            env={**os.environ, "PYTHONHASHSEED": seed},
            text=True,
        )
        for seed in ("1", "2")
    ]
    assert outputs[0] == outputs[1]
    assert any(LocalEmbeddingEngine.get_embedding("loan interest rate"))


def test_chunk_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError):
        DocumentService.chunk_document_text([(1, "one two three")], chunk_size=2, chunk_overlap=2)


def test_chunks_overlap_and_keep_page_numbers():
    chunks = DocumentService.chunk_document_text([(3, "one two three four")], chunk_size=3, chunk_overlap=1)
    assert [c["content"] for c in chunks] == ["one two three", "three four"]
    assert [c["page_number"] for c in chunks] == [3, 3]
