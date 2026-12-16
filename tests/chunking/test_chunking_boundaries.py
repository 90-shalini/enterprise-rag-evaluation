import logging

import pytest

from src.chunking import chunk_text


logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
    ("text", "size", "overlap", "expected"),
    [
        ("one two", 1, 0, ["one", "two"]),
        ("one two three", 4, 2, ["one two three"]),
        ("one two three four", 4, 2, ["one two three four"]),
        (
            "one two three four five",
            4,
            2,
            ["one two three four", "three four five"],
        ),
        (
            "one two three four five",
            4,
            0,
            ["one two three four", "five"],
        ),
        (
            "one two three four five",
            4,
            3,
            ["one two three four", "two three four five"],
        ),
    ],
    ids=[
        "size-one",
        "text-shorter-than-size",
        "text-equal-to-size",
        "text-one-word-over-size-with-overlap",
        "zero-overlap",
        "maximum-valid-overlap",
    ],
)
def test_valid_chunking_boundaries(text, size, overlap, expected):
    logger.info(
        "Checking valid boundary: word_count=%d, size=%d, overlap=%d",
        len(text.split()),
        size,
        overlap,
    )

    result = chunk_text(text, size=size, overlap=overlap)

    assert result == expected
    logger.info("Boundary produced expected chunks: %s", result)


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(0, 0), (-1, 0)],
    ids=["zero-size", "negative-size"],
)
def test_rejects_chunk_size_at_or_below_zero(size, overlap):
    logger.info("Checking invalid chunk size=%r", size)
    with pytest.raises(ValueError):
        chunk_text("some words", size=size, overlap=overlap)


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(4, -1), (4, 4), (4, 5)],
    ids=["negative-overlap", "overlap-equals-size", "overlap-greater-than-size"],
)
def test_rejects_overlap_outside_valid_range(size, overlap):
    logger.info("Checking invalid overlap=%r for size=%d", overlap, size)
    with pytest.raises(ValueError):
        chunk_text("some words", size=size, overlap=overlap)


@pytest.mark.parametrize("text", ["", "   \n\t  "], ids=["empty", "whitespace-only"])
def test_empty_text_boundaries_return_no_chunks(text):
    logger.info("Checking empty text boundary")
    assert chunk_text(text) == []


@pytest.mark.parametrize("text", [None, 42, ["some", "words"]], ids=["none", "integer", "list"])
def test_rejects_invalid_text_types(text):
    logger.info("Checking invalid text type %s", type(text).__name__)
    with pytest.raises(TypeError, match="text must be a string"):
        chunk_text(text)


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(4.0, 1), ("4", 1), (4, 1.0), (4, "1")],
    ids=["float-size", "string-size", "float-overlap", "string-overlap"],
)
def test_rejects_noninteger_configuration_types(size, overlap):
    logger.info("Checking invalid configuration types: size=%r, overlap=%r", size, overlap)
    with pytest.raises(TypeError, match="size and overlap must be integers"):
        chunk_text("some words", size=size, overlap=overlap)


@pytest.mark.parametrize(
    "text",
    [
        "Use C++, email user@example.com, and enter <Project_Name>!",
        "café 東京 🙂 C++",
        "repeat repeat words repeat",
    ],
    ids=["special-characters", "unicode", "repeated-words"],
)
def test_preserves_special_unicode_and_repeated_text(text):
    logger.info("Checking content preservation for text: %s", text)
    chunks = chunk_text(text, size=3, overlap=1)

    reconstructed_words = []
    for index, chunk in enumerate(chunks):
        words = chunk.split()
        reconstructed_words.extend(words if index == 0 else words[1:])

    assert reconstructed_words == text.split()
