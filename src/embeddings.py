import argparse
import json
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
EMBEDDINGS_DIR = PROJECT_DIR / "data" / "embeddings"
MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_BATCH_SIZE = 32


def read_chunk_file(chunk_file):
    """Load and validate chunk records written by the chunking pipeline."""
    chunk_file = Path(chunk_file)
    records = json.loads(chunk_file.read_text(encoding="utf-8"))

    if not isinstance(records, list):
        raise ValueError("chunk file must contain a JSON list of records")

    for index, record in enumerate(records):
        if not isinstance(record, dict) or not isinstance(record.get("text"), str):
            raise ValueError(f"chunk record at index {index} must contain text")

    return records


def build_embedding_batches(chunk_records, batch_size=DEFAULT_BATCH_SIZE):
    """Split chunk records into batches for model encoding."""
    if type(batch_size) is not int:
        raise TypeError("batch_size must be an integer")
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")

    return [
        chunk_records[start:start + batch_size]
        for start in range(0, len(chunk_records), batch_size)
    ]


def build_embedding_records(chunk_records, model=None, batch_size=DEFAULT_BATCH_SIZE):
    """Add normalized model embeddings and word counts to chunk records."""
    if not chunk_records:
        return []

    if model is None:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer(MODEL_NAME)

    embedding_records = []
    for batch in build_embedding_batches(chunk_records, batch_size=batch_size):
        embeddings = model.encode(
            [record["text"] for record in batch],
            batch_size=batch_size,
            normalize_embeddings=True,
        )
        for record, embedding in zip(batch, embeddings, strict=True):
            embedding_records.append(
                {
                    **record,
                    "chunk_word_count": len(record["text"].split()),
                    "embedding_model": MODEL_NAME,
                    "embedding": embedding.tolist(),
                }
            )

    return embedding_records


def embed_chunk_file(
    chunk_file,
    output_dir=EMBEDDINGS_DIR,
    model=None,
    batch_size=DEFAULT_BATCH_SIZE,
):
    """Read a chunk JSON file, embed its records, and write an output JSON file."""
    chunk_file = Path(chunk_file)
    records = read_chunk_file(chunk_file)
    embedding_records = build_embedding_records(
        records,
        model=model,
        batch_size=batch_size,
    )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{chunk_file.stem}_embeddings.json"
    output_file.write_text(
        json.dumps(embedding_records, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )
    return output_file


def main():
    parser = argparse.ArgumentParser(description="Generate embeddings from a chunk JSON file.")
    parser.add_argument("chunk_file", type=Path, help="Path to a chunking output JSON file")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help=f"Number of chunks to encode per batch (default: {DEFAULT_BATCH_SIZE})",
    )
    args = parser.parse_args()

    output_file = embed_chunk_file(args.chunk_file, batch_size=args.batch_size)
    print(f"Embeddings written to {output_file}")


if __name__ == "__main__":
    main()
