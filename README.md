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
│   └── chunking.py            # Chunking and JSON output implementation
├── tests/                     # pytest and unittest coverage
├── .gitignore
└── README.md
```

## Requirements

- Python 3.9 or newer
- `pytest` for running the test suite

No third-party packages are required by the application itself.

## Setup

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install pytest
```

If PowerShell blocks virtual environment activation, allow scripts for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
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
  "text": "The chunk text is stored here."
}
```

- `document_id` is a stable 12-character hash derived from the source filename.
- `chunk_id` combines the document ID and a three-digit, one-based chunk sequence.
- `source` is the original input filename.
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
