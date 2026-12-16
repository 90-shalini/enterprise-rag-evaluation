# Architecture

## Overview

This project is a local Python pipeline for producing word-based text chunks, comparing chunk-size/overlap profiles, and generating normalized text embeddings. It has no database, web service, vector store, or query-time retrieval component.

```mermaid
flowchart LR
   Please refer diagram
```

## Components

### `src/chunking.py`

Owns the implementation and default directory paths.

- `chunk_text` validates its arguments, splits text on whitespace, and produces chunks bounded by a word count. The step between chunk starts is `size - overlap`.
- `build_chunk_records` wraps each chunk with `document_id`, `chunk_id`, `source`, and `text` fields.
- `chunk_input_files` reads `.txt` files in filename order, creates records, and writes one timestamped JSON file per source.
- `write_chunks_to_json` creates the destination directory as needed and serializes UTF-8 JSON with readable indentation.
- The module's command-line entry point processes the default input and output directories.

### `evaluations/evaluate_chunking.py`

Defines five named profiles (A through E) and invokes the shared batch function once per profile. Each profile writes to a separate subdirectory below the selected output directory, making its artifacts distinguishable from the other profiles.

### `src/embeddings.py`

Loads chunk records from a chunking JSON output, batches their text, and encodes each batch with the `all-MiniLM-L6-v2` Sentence Transformers model. Embedding records retain the original chunk metadata and add the actual word count, model name, and normalized vector. The resulting JSON file is written under `data/embeddings/` by default.

### `data/`

- `data/input/` contains source `.txt` files.
- `data/chunks/` contains generated chunk JSON artifacts, organized into profile subdirectories when using the evaluation runner.
- `data/embeddings/` contains generated embedding JSON artifacts.

### `tests/`

Contains unit and file-processing tests for chunk boundaries, validation, content preservation, metadata, identifiers, and batch behavior.

## Data Flow

1. The caller supplies an input directory, output directory, chunk size, and overlap, or uses the defaults.
2. Input `.txt` files are selected and sorted by filename, then decoded as UTF-8.
3. Each source is split into whitespace-delimited words. Each chunk contains at most `size` words; subsequent chunks start `size - overlap` words after the preceding start.
4. A source-derived document ID and one-based sequential chunk IDs are attached to each chunk.
5. Records are written as a JSON list to a timestamped file named from the source stem.
6. In evaluation mode, this process is repeated for each named profile in a dedicated output folder.
7. An embedding run reads a selected chunk JSON file, encodes the record texts in batches, and writes enriched records to `data/embeddings/`.

## Record Contract

Each record has exactly these fields:

| Field | Meaning |
|---|---|
| `document_id` | `DOC_` plus the first 12 uppercase hexadecimal characters of SHA-256 over the source name. |
| `chunk_id` | Document ID plus `_CH` and a three-digit, one-based sequence number. |
| `source` | Source filename, including extension. |
| `chunk_size` | Configured maximum number of words per chunk. |
| `text` | Whitespace-normalized chunk text. |

## Boundaries and Constraints

- Chunk size and overlap are word counts, not token counts or character counts.
- Splitting uses Python whitespace semantics and joining uses a single space; exact whitespace formatting is not retained.
- Stable document IDs are based on the source filename rather than file contents. Different contents under the same name share a document ID; changing the filename changes it.
- Output timestamps make artifact filenames unique across runs; generated JSON is not an authoritative database or immutable version store.
- New chunk records store the configured chunk size. Older generated chunk JSON may not have this field; embedding output still includes each chunk's observed word count.
- Embedding generation is implemented; indexing, retrieval, ranking, and answer evaluation remain outside the current pipeline.
