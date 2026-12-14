import logging
from pathlib import Path

import pytest

from src.chunking import build_chunk_records, chunk_text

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


def test_configured_overlap_is_preserved_between_chunks():
    logger.info("Checking configured overlap between adjacent chunks")
    overlap = 2
    chunks = chunk_text("one two three four five six seven", size=4, overlap=overlap)

    assert len(chunks) > 1
    for previous, current in zip(chunks, chunks[1:]):
        assert previous.split()[-overlap:] == current.split()[:overlap]
    logger.info("Configured overlap is present in every adjacent chunk pair")


def test_each_chunk_has_a_unique_identifier():
    logger.info("Checking chunk identifiers are unique")
    chunks = build_chunk_records(
        "one two three four five six", source_name="sample.txt", size=3, overlap=1
    )

    identifiers = [chunk["chunk_id"] for chunk in chunks]
    assert len(identifiers) == len(set(identifiers))
    logger.info("All %d chunk identifiers are unique", len(identifiers))


def test_each_chunk_maps_to_the_source_document():
    logger.info("Checking source document mapping in chunk records")
    chunks = build_chunk_records(
        "one two three four", source_name="enterprise_help.txt", size=2, overlap=0
    )

    assert chunks
    assert all(chunk["source"] == "enterprise_help.txt" for chunk in chunks)
    logger.info("All chunk records map to enterprise_help.txt")


def test_instruction_chunk_keeps_prerequisite_context():
    logger.info("Checking prerequisite context stays with the instruction")
    text = "Prerequisite manager approval Instruction submit request"
    chunks = chunk_text(text, size=4, overlap=2)

    instruction_chunks = [chunk.lower().split() for chunk in chunks if "submit" in chunk.lower()]

    assert instruction_chunks
    assert all("approval" in chunk for chunk in instruction_chunks)
    logger.info("Instruction chunks retain the approval prerequisite context")


def test_identical_inputs_and_configurations_produce_identical_chunks():
    logger.info("Checking chunking is repeatable for identical inputs")
    text = "one two three four five six seven"

    first_result = build_chunk_records(text, source_name="sample.txt", size=4, overlap=2)
    second_result = build_chunk_records(text, source_name="sample.txt", size=4, overlap=2)

    assert first_result == second_result
    logger.info("Identical inputs produced identical chunk records")


def test_updated_source_produces_updated_chunks():
    logger.info("Checking updated source text produces updated chunks")
    original_chunks = build_chunk_records(
        "Project approval is required", source_name="project_help.txt", size=10, overlap=2
    )
    updated_chunks = build_chunk_records(
        "Project owner approval is required", source_name="project_help.txt", size=10, overlap=2
    )

    assert original_chunks[0]["text"] == "Project approval is required"
    assert updated_chunks[0]["text"] == "Project owner approval is required"
    assert updated_chunks != original_chunks
    logger.info("Updated source text is reflected in the generated chunks")


def test_special_characters_are_preserved_in_chunk_text():
    logger.info("Checking special characters are preserved in chunk text")
    text = "Use C++, email user@example.com, and enter <Project_Name>!"

    chunks = chunk_text(text, size=20, overlap=2)

    assert chunks == [text]
    logger.info("Special characters were preserved")


def test_empty_or_whitespace_only_text_produces_no_chunks():
    logger.info("Checking empty and whitespace-only text")
    assert chunk_text("") == []
    assert chunk_text("   \n\t  ") == []
    logger.info("Empty and whitespace-only inputs produced no chunks")


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(0, 0), (-1, 0)],
    ids=["zero-chunk-size", "negative-chunk-size"],
)
def test_rejects_nonpositive_chunk_size(size, overlap):
    logger.info("Checking rejection of chunk size=%r and overlap=%r", size, overlap)
    with pytest.raises(ValueError):
        chunk_text("some words", size=size, overlap=overlap)


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(3, -1), (3, 3), (3, 4)],
    ids=["negative-overlap", "overlap-equals-size", "overlap-exceeds-size"],
)
def test_rejects_invalid_overlap(size, overlap):
    logger.info("Checking rejection of chunk size=%r and overlap=%r", size, overlap)
    with pytest.raises(ValueError):
        chunk_text("some words", size=size, overlap=overlap)


@pytest.mark.parametrize("text", [None, 42, ["some", "words"]], ids=["none", "integer", "list"])
def test_rejects_invalid_text_type(text):
    logger.info("Checking rejection of text input type %s", type(text).__name__)
    with pytest.raises(TypeError, match="text must be a string"):
        chunk_text(text)


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(3.5, 1), ("3", 1), (3, 1.5), (3, "1")],
    ids=["float-size", "string-size", "float-overlap", "string-overlap"],
)
def test_rejects_invalid_configuration_types(size, overlap):
    logger.info("Checking rejection of size=%r and overlap=%r", size, overlap)
    with pytest.raises(TypeError, match="size and overlap must be integers"):
        chunk_text("some words", size=size, overlap=overlap)
