# Architectural Decisions

This document records decisions reflected in the current implementation. These are concise project records, not claims that a formal review process has taken place.

## ADR-001: Use Word-Based Chunking

**Status:** Accepted

**Context:** The project needs a simple baseline for comparing chunk sizes and overlap without adding model or tokenizer dependencies.

**Decision:** Split documents using whitespace-delimited words. Limit each chunk to a configurable word count and advance the next chunk by `size - overlap` words.

**Consequences:** The behavior is deterministic, inexpensive, and easy to test. Word counts do not correspond to model token limits, and joining words with spaces normalizes the source whitespace. A tokenizer-aware strategy may be needed for a specific embedding model.

## ADR-002: Make Chunk Size and Overlap Configurable

**Status:** Accepted

**Context:** Chunking parameters affect context continuity and chunk granularity; comparisons need to hold the input constant while changing these values.

**Decision:** Expose `size` and `overlap` as integer arguments and validate `size > 0` and `0 <= overlap < size`. Provide five named profiles in the evaluation module.

**Consequences:** Profiles can be compared using the same processing path. The current profiles are fixed in code; changing them requires editing the configuration mapping.

## ADR-003: Preserve Source and Chunk Identity in Each Record

**Status:** Accepted

**Context:** Generated chunks need to be attributable to their original source and ordered within that source when consumed by downstream experiments.

**Decision:** Include `document_id`, `chunk_id`, `source`, `chunk_size`, and `text` on every record. Derive the document ID from the source filename and form chunk IDs from that ID and a sequential number.

**Consequences:** IDs are stable for the same source filename and chunk ordering. They are not content-addressed: updating a document without renaming it retains the document ID, while chunk IDs may refer to different text after regeneration. Consumers should treat output files as run artifacts, not as a global ID registry.

## ADR-004: Use JSON Files as the Interchange Format

**Status:** Accepted

**Context:** The current evaluation pipeline needs portable, inspectable artifacts and does not require persistent services.

**Decision:** Write a JSON list of chunk records per source file, using UTF-8, indentation, and timestamped output filenames.

**Consequences:** Artifacts are easy to inspect and pass to downstream tools without runtime dependencies. File-based output does not provide querying, concurrent writes, transactional updates, or built-in retention management.

## ADR-005: Isolate Evaluation Profiles by Output Directory

**Status:** Accepted

**Context:** Running multiple chunking profiles on the same input should not mix their generated artifacts.

**Decision:** Write each named profile to a separate subdirectory under the configured chunks directory.

**Consequences:** Results are easy to distinguish and compare by profile. This project currently generates artifacts but does not calculate retrieval metrics or declare a best-performing profile.
