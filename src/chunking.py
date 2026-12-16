import hashlib
import json
from datetime import datetime
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
CHUNKS_DIR = DATA_DIR / "chunks"


def chunk_text(text, size=30, overlap=5):
    """Split text into word-based chunks with a configurable overlap.

    Args:
        text: Source text to split.
        size: Maximum number of words in each chunk; must be a positive integer.
        overlap: Number of words shared by neighboring chunks; must be an integer
            from zero up to (but not including) ``size``.

    Returns:
        A list of chunk strings. Empty or whitespace-only text returns an empty list.

    Raises:
        TypeError: If ``text`` is not a string or the configuration is not integer.
        ValueError: If ``size`` or ``overlap`` is outside the valid range.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if type(size) is not int or type(overlap) is not int:
        raise TypeError("size and overlap must be integers")

    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("size must be positive and overlap must be between 0 and size")

    words = text.split()
    chunks = []

    for start in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break

    return chunks


def build_chunk_records(text, source_name, size=30, overlap=5):
    """Create metadata records for chunks from a source document.

    The document ID is a stable hash of ``source_name``; each chunk ID combines
    that document ID with the chunk's one-based sequence number.

    Args:
        text: Source document text to split.
        source_name: Non-empty name of the source document.
        size: Maximum number of words in each chunk.
        overlap: Number of words shared by neighboring chunks.

    Returns:
        A list of dictionaries containing ``document_id``, ``chunk_id``,
        ``source``, ``chunk_size``, and ``text`` fields.

    Raises:
        TypeError: If text, source name, or configuration types are invalid.
        ValueError: If the chunk size or overlap is outside the valid range.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not isinstance(source_name, str) or not source_name.strip():
        raise TypeError("source_name must be a non-empty string")

    if type(size) is not int or type(overlap) is not int:
        raise TypeError("size and overlap must be integers")

    if size <= 0 or not 0 <= overlap < size:
        raise ValueError(
            "size must be positive and overlap must satisfy "
            "0 <= overlap < size"
        )
    document_hash = hashlib.sha256(source_name.encode("utf-8")).hexdigest()[:12].upper()
    document_id = f"DOC_{document_hash}"

    return [
        {
            "document_id": document_id,
            "chunk_id": f"{document_id}_CH{i + 1:03d}",
            "source": source_name,
            "chunk_size": size,
            "text": chunk,
        }
        for i, chunk in enumerate(chunk_text(text, size=size, overlap=overlap))
    ]


def write_chunks_to_json(chunks, output_dir=DATA_DIR, file_prefix="chunks"):
    """Write chunk records to a new timestamped JSON file.

    Args:
        chunks: Iterable of chunk records that can be serialized as JSON.
        output_dir: Directory where the JSON file will be created.
        file_prefix: Prefix used in the generated JSON filename.

    Returns:
        The path to the newly written JSON file.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output_path = output_dir / f"{file_prefix}_{timestamp}.json"
    output_path.write_text(
        json.dumps(chunks, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )
    return output_path


def chunk_input_files(input_dir=INPUT_DIR, output_dir=CHUNKS_DIR, size=30, overlap=5):
    """Chunk every text file in an input directory into a separate JSON file.

    Each source file receives a stable document ID derived from its filename.
    Output filenames include the source stem and a timestamp.

    Args:
        input_dir: Directory containing source ``.txt`` files.
        output_dir: Directory for generated per-document chunk JSON files.
        size: Maximum number of words in each chunk.
        overlap: Number of words shared by neighboring chunks.

    Returns:
        A list of paths to the generated JSON files, in source filename order.
    """
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")

    output_paths = []
    for source_path in sorted(input_dir.glob("*.txt")):
        text = source_path.read_text(encoding="utf-8")
        records = build_chunk_records(
            text,
            source_name=source_path.name,
            size=size,
            overlap=overlap,
        )
        output_paths.append(
            write_chunks_to_json(
                records,
                output_dir=output_dir,
                file_prefix=f"{source_path.stem}_chunks",
            )
        )

    return output_paths


def main():
    """Chunk all input text files and save one JSON file per source."""
    output_paths = chunk_input_files()
    for output_path in output_paths:
        print(f"Chunks written to {output_path}")
    if not output_paths:
        print(f"No .txt files found in {INPUT_DIR}")


if __name__ == "__main__":
    main()
