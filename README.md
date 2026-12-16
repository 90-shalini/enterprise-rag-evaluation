# Enterprise RAG Evaluation

A Python project for evaluating word-based text chunking strategies for Retrieval-Augmented Generation (RAG) systems.

The project reads enterprise documents, splits them into configurable chunks, adds stable source metadata, and writes the generated records as JSON for downstream retrieval experiments.

## Features

- Configurable chunk size and overlap
- Word-based chunking with no overlap or overlap between adjacent chunks
- Stable document and sequential chunk identifiers
- Separate JSON output for each source document
- Timestamped output filenames
- Batch generation across five named chunking configurations
- Unit and integration-style tests covering boundaries, metadata, and batch processing

## Project Structure

```text
enterprise_rag_evaluation/
├── data/
│   ├── input/                 # Source text documents
│   └── chunks/                # Generated chunk JSON files
├── evaluations/
│   └── evaluate_chunking.py   # Batch chunking configurations
├── src/
│   ├── chunking.py            # Chunking and JSON output implementation
│   └── embeddings.py          # Chunk loading and embedding generation
├── tests/                     # pytest and unittest coverage
├── .gitignore
└── README.md
```

## Requirements

- Python 3.9 or newer
- `sentence-transformers` for generating embeddings
- `pytest` for running the test suite

The first embedding run may download the configured model if it is not already cached.

## Setup

From the repository root:

```powershell
python -m venv rag_evaluations
.\rag_evaluations\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirement.txt
```

If PowerShell blocks virtual environment activation, allow scripts for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\rag_evaluations\Scripts\Activate.ps1
```

## Usage

### Chunk all source files

Place `.txt` files in `data/input`, then run:

```powershell
python src/chunking.py
```

This creates one timestamped JSON file per source document under `data/chunks`.

### Run all evaluation configurations

```powershell
python evaluations/evaluate_chunking.py
```

Each configuration writes to its own subdirectory under `data/chunks`:

| Configuration | Chunk size | Overlap | Output directory |
|---|---:|---:|---|
| A | 15 words | 0 words | `data/chunks/A_small_no_overlap/` |
| B | 15 words | 5 words | `data/chunks/B_small_with_overlap/` |
| C | 20 words | 3 words | `data/chunks/C_medium/` |
| D | 30 words | 5 words | `data/chunks/D_large/` |
| E | 50 words | 10 words | `data/chunks/E_extra_large/` |

### Generate embeddings from a chunk file

Run the embedding command with a chunk JSON file:

```powershell
python src/embeddings.py data/chunks/enterprise_help_chunks_20261214_111543_942606.json
```

Or call the function from Python:

```python
from src.embeddings import embed_chunk_file

embedding_file = embed_chunk_file(
  "data/chunks/enterprise_help_chunks_20261214_111543_942606.json",
  batch_size=32,
)
print(embedding_file)
```

The output JSON is written under `data/embeddings/` by default. Each record retains its chunk metadata and adds `chunk_word_count`, `embedding_model`, and a normalized `embedding` vector. New chunking outputs include the configured `chunk_size`; older files without it remain readable and still provide the actual word count.

### Use the chunking API

```python
from src.chunking import build_chunk_records, chunk_text

chunks = chunk_text(
    "Enterprise retrieval requires relevant and accurate context.",
    size=6,
    overlap=2,
)

records = build_chunk_records(
    "Enterprise retrieval requires relevant and accurate context.",
    source_name="enterprise.txt",
    size=6,
    overlap=2,
)
```

## Chunk Record Format

Each JSON file contains a list of records:

```json
{
  "document_id": "DOC_123456789ABC",
  "chunk_id": "DOC_123456789ABC_CH001",
  "source": "enterprise_manual.txt",
  "chunk_size": 30,
  "text": "The chunk text is stored here."
}
```

- `document_id` is a stable 12-character hash derived from the source filename.
- `chunk_id` combines the document ID and a three-digit, one-based chunk sequence.
- `source` is the original input filename.
- `chunk_size` is the configured maximum chunk size in words.
- `text` contains the chunk content.

## Validation

Run the complete test suite from the repository root:

```powershell
python -m pytest
```

The tests validate chunk boundaries, overlap behavior, invalid parameters, metadata, content preservation, source-specific output files, and batch configurations.

## Notes

- Chunk size and overlap are measured in words.
- Overlap must be greater than or equal to zero and strictly smaller than chunk size.
- Empty or whitespace-only input produces no chunks.
- Generated JSON files are data artifacts and can be ignored or removed before committing when they are not needed as evaluation fixtures.
