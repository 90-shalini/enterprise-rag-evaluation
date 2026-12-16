import logging

from src.chunking import build_chunk_records


logger = logging.getLogger(__name__)


def test_chunk_records_contain_expected_metadata_fields():
    logger.info("Checking metadata fields on each chunk record")
    records = build_chunk_records(
        "alpha beta gamma delta", source_name="manual.txt", size=2, overlap=0
    )

    assert records
    assert all(
        set(record) == {"document_id", "chunk_id", "source", "chunk_size", "text"}
        for record in records
    )
    assert all(record["chunk_size"] == 2 for record in records)
    logger.info("All chunk records contain the expected metadata fields")


def test_chunk_ids_are_unique_and_sequential_for_the_document():
    logger.info("Checking unique sequential chunk IDs")
    records = build_chunk_records(
        "alpha beta gamma delta", source_name="manual.txt", size=2, overlap=0
    )

    document_id = records[0]["document_id"]
    expected_ids = [f"{document_id}_CH{i:03d}" for i in range(1, len(records) + 1)]

    assert [record["chunk_id"] for record in records] == expected_ids
    assert all(record["document_id"] == document_id for record in records)
    logger.info("Chunk IDs are sequential and share document ID %s", document_id)


def test_document_id_is_stable_for_a_source_and_differs_between_sources():
    logger.info("Checking source-derived document IDs")
    first_call = build_chunk_records("alpha beta", source_name="manual.txt")
    repeated_call = build_chunk_records("alpha beta", source_name="manual.txt")
    other_source = build_chunk_records("alpha beta", source_name="guide.txt")

    assert first_call[0]["document_id"] == repeated_call[0]["document_id"]
    assert first_call[0]["document_id"] != other_source[0]["document_id"]
    logger.info("Document IDs are stable per source and differ across sources")


def test_source_name_and_chunk_text_are_preserved_in_metadata():
    logger.info("Checking source and text values in chunk metadata")
    records = build_chunk_records(
        "alpha beta gamma delta", source_name="manual.txt", size=2, overlap=0
    )

    assert [record["source"] for record in records] == ["manual.txt", "manual.txt"]
    assert [record["text"] for record in records] == ["alpha beta", "gamma delta"]
    logger.info("Source names and chunk text match the generated chunks")
