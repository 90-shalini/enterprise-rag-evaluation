"""Named chunk size and overlap configurations for chunking evaluation."""

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.chunking import CHUNKS_DIR, INPUT_DIR, chunk_input_files


CHUNKING_CONFIGS = {
    "A": {
        "name": "small_no_overlap",
        "size": 15,
        "overlap": 0,
    },
    "B": {
        "name": "small_with_overlap",
        "size": 15,
        "overlap": 5,
    },
    "C": {
        "name": "medium",
        "size": 20,
        "overlap": 3,
    },
    "D": {
        "name": "large",
        "size": 30,
        "overlap": 5,
    },
    "E": {
        "name": "extra_large",
        "size": 50,
        "overlap": 10,
    },
}


def run_chunking_configurations(input_dir=INPUT_DIR, output_dir=CHUNKS_DIR):
    """Run the batch chunking process once for each named configuration.

    Each configuration writes its chunk files to a separate subdirectory of
    ``output_dir``. The returned dictionary maps each configuration key to its
    generated file paths.
    """
    output_dir = Path(output_dir)
    results = {}

    for config_id, config in CHUNKING_CONFIGS.items():
        config_dir = output_dir / f"{config_id}_{config['name']}"
        results[config_id] = chunk_input_files(
            input_dir=input_dir,
            output_dir=config_dir,
            size=config["size"],
            overlap=config["overlap"],
        )

    return results


def main():
    """Generate chunk files for every configured size and overlap pair."""
    results = run_chunking_configurations()
    for config_id, output_paths in results.items():
        print(f"Configuration {config_id} ({CHUNKING_CONFIGS[config_id]['name']}):")
        for output_path in output_paths:
            print(f"  {output_path}")


if __name__ == "__main__":
    main()
