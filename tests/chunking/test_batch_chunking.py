import json
import logging

from src.chunking import chunk_input_files


logger = logging.getLogger(__name__)


def test_input_files_are_written_as_separate_chunk_files(tmp_path):
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "chunks"
    input_dir.mkdir()
    (input_dir / "project.txt").write_text("project plan has milestones", encoding="utf-8")
    (input_dir / "portfolio.txt").write_text("portfolio tracks investments", encoding="utf-8")

    logger.info("Chunking multiple input documents from %s", input_dir)
    output_paths = chunk_input_files(input_dir=input_dir, output_dir=output_dir, size=3, overlap=1)

    assert len(output_paths) == 2
    assert all(path.parent == output_dir for path in output_paths)
    assert all(path.exists() for path in output_paths)
    assert {path.name.split("_chunks_")[0] for path in output_paths} == {
        "project",
        "portfolio",
    }

    records_by_source = {}
    for output_path in output_paths:
        records = json.loads(output_path.read_text(encoding="utf-8"))
        assert records
        source_name = records[0]["source"]
        records_by_source[source_name] = records
        assert all(record["source"] == source_name for record in records)
        assert all(
            record["chunk_id"].startswith(f"{record['document_id']}_CH")
            for record in records
        )

    assert set(records_by_source) == {"project.txt", "portfolio.txt"}
    assert (
        records_by_source["project.txt"][0]["document_id"]
        != records_by_source["portfolio.txt"][0]["document_id"]
    )
    logger.info("Each input produced a separate chunk file with its own document ID")


def test_input_folder_without_text_files_returns_no_outputs(tmp_path):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "notes.md").write_text("not a text input file", encoding="utf-8")

    logger.info("Checking behavior when the input folder has no .txt files")
    assert chunk_input_files(input_dir=input_dir, output_dir=tmp_path / "chunks") == []
