import logging
from pathlib import Path

from src.chunking import chunk_text

logger = logging.getLogger(__name__)


def test_no_content_is_lost_during_chunking():
    logger.info("Checking that chunking preserves source document content")
    project_dir = Path(__file__).resolve().parents[1]
    source_text = (project_dir / "data" / "input" / "enterprise_help.txt").read_text(
        encoding="utf-8"
    )

    chunk_size = 30
    overlap = 5
    chunks = chunk_text(source_text, size=chunk_size, overlap=overlap)
    logger.info("Generated %d chunks from the help document", len(chunks))

    reconstructed_words = []
    for index, chunk in enumerate(chunks):
        chunk_words = chunk.split()
        reconstructed_words.extend(chunk_words if index == 0 else chunk_words[overlap:])

    assert reconstructed_words == source_text.split()
    logger.info("All source words were preserved in order")
