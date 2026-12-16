import json

import pytest

from src.embeddings import (
    MODEL_NAME,
    build_embedding_batches,
    build_embedding_records,
    embed_chunk_file,
    read_chunk_file,
)


class FakeVector:
    def __init__(self, values):
        self.values = values

    def tolist(self):
        return self.values


class FakeModel:
    def __init__(self):
        self.calls = []

    def encode(self, texts, batch_size, normalize_embeddings):
        self.calls.append((texts, batch_size, normalize_embeddings))
        return [FakeVector([float(len(text)), 1.0]) for text in texts]


def test_read_chunk_file_loads_chunk_records(tmp_path):
    chunk_file = tmp_path / "chunks.json"
    records = [{"chunk_id": "DOC_CH001", "chunk_size": 10, "text": "alpha beta"}]
    chunk_file.write_text(json.dumps(records), encoding="utf-8")

    assert read_chunk_file(chunk_file) == records


def test_read_chunk_file_rejects_records_without_text(tmp_path):
    chunk_file = tmp_path / "chunks.json"
    chunk_file.write_text(json.dumps([{"chunk_id": "DOC_CH001"}]), encoding="utf-8")

    with pytest.raises(ValueError, match="must contain text"):
        read_chunk_file(chunk_file)


def test_build_embedding_batches_splits_records_in_order():
    records = [{"text": str(index)} for index in range(5)]

    batches = build_embedding_batches(records, batch_size=2)

    assert [[record["text"] for record in batch] for batch in batches] == [
        ["0", "1"],
        ["2", "3"],
        ["4"],
    ]


def test_build_embedding_records_encodes_batches_and_keeps_metadata():
    model = FakeModel()
    records = [
        {"chunk_id": f"DOC_CH00{index}", "chunk_size": 10, "text": text}
        for index, text in enumerate(["alpha beta", "gamma", "delta epsilon zeta"], start=1)
    ]

    result = build_embedding_records(records, model=model, batch_size=2)

    assert [call[0] for call in model.calls] == [
        ["alpha beta", "gamma"],
        ["delta epsilon zeta"],
    ]
    assert all(call[1:] == (2, True) for call in model.calls)
    assert [record["chunk_word_count"] for record in result] == [2, 1, 3]
    assert [record["chunk_id"] for record in result] == [record["chunk_id"] for record in records]
    assert all(record["embedding_model"] == MODEL_NAME for record in result)
    assert all(record["embedding"] == [float(len(record["text"])), 1.0] for record in result)


def test_embed_chunk_file_writes_enriched_records(tmp_path):
    chunk_file = tmp_path / "source_chunks.json"
    chunk_file.write_text(
        json.dumps([{"chunk_id": "DOC_CH001", "chunk_size": 10, "text": "alpha beta"}]),
        encoding="utf-8",
    )

    output_file = embed_chunk_file(
        chunk_file,
        output_dir=tmp_path / "embeddings",
        model=FakeModel(),
        batch_size=4,
    )

    result = json.loads(output_file.read_text(encoding="utf-8"))
    assert output_file.name == "source_chunks_embeddings.json"
    assert result[0]["chunk_word_count"] == 2
    assert result[0]["chunk_size"] == 10
    assert result[0]["embedding"] == [float(len("alpha beta")), 1.0]


def test_build_embedding_batches_requires_positive_integer_size():
    with pytest.raises(ValueError, match="must be positive"):
        build_embedding_batches([{"text": "alpha"}], batch_size=0)

    with pytest.raises(TypeError, match="must be an integer"):
        build_embedding_batches([{"text": "alpha"}], batch_size=1.5)
