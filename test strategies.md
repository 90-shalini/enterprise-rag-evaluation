# Test Strategy

## Purpose

Verify that text chunking is correct, preserves input content, produces usable metadata, and writes deterministic per-source outputs. Tests focus on the current chunk-generation pipeline; retrieval quality and end-to-end RAG behavior are outside this repository's implemented scope.

## Test Levels

### Unit tests

Exercise `chunk_text` and `build_chunk_records` directly. Cover:

- Valid chunk sizes, overlap values, and boundary cases, including shorter-than-size and exact-size text.
- Empty and whitespace-only text.
- Rejection of non-string text, non-integer configuration, nonpositive size, and overlap outside `0 <= overlap < size`.
- Preservation of word order, punctuation, Unicode, and repeated words.
- Correct chunk metadata, sequential unique chunk IDs, stable source-derived document IDs, and repeatability for identical inputs.

### File-processing tests

Use temporary input and output directories to verify that `.txt` files are processed in sorted order, each source produces its own timestamped JSON file, records retain source metadata, and a directory with no text files produces no outputs. Missing input directories should raise `FileNotFoundError`.

### Configuration tests

Exercise the named chunking profiles through the evaluation runner. Verify that every profile is invoked with its configured size and overlap and writes into its own output subdirectory.

## Running Tests

From the repository root:

```powershell
python -m pytest .\tests
```

Run an individual test module while diagnosing a failure:

```powershell
python -m pytest .\tests\test_chunking_boundaries.py
```

## Quality Expectations

- Prefer assertions on observable results: chunk content, metadata fields, output paths, and JSON readability.
- Keep filesystem tests isolated with pytest's `tmp_path`; do not rely on or overwrite generated files under `data/chunks`.
- For overlap-enabled chunking, reconstruct the original word sequence by excluding the duplicated prefix from each subsequent chunk.
- Run the full suite after changes to chunking rules, identifiers, serialization, or evaluation configuration.

## Gaps to Consider

The existing tests do not establish retrieval precision/recall, answer quality, performance on very large documents, resilience to malformed encodings, or compatibility with a downstream vector store. Add such tests when those integrations or evaluation metrics become part of the project.
