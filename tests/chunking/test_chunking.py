import logging
import unittest

from src.chunking import build_chunk_records, chunk_text

logger = logging.getLogger(__name__)


class ChunkTextTests(unittest.TestCase):
    def test_chunks_words_with_overlap(self):
        logger.info("Checking chunk boundaries and configured overlap")
        self.assertEqual(
            chunk_text("one two three four five", size=3, overlap=1),
            ["one two three", "three four five"],
        )
        logger.info("Chunk boundaries and overlap matched expectations")

    def test_rejects_invalid_overlap(self):
        logger.info("Checking invalid overlap is rejected")
        with self.assertRaises(ValueError):
            chunk_text("some text", size=3, overlap=3)
        logger.info("Invalid overlap raised ValueError as expected")

    def test_builds_chunk_records(self):
        logger.info("Checking chunk record content and identifiers")
        records = build_chunk_records(
            "one two three four", source_name="sample.txt", size=2, overlap=0
        )

        self.assertEqual(records[0], {
            "chunk_id": f"{records[0]['document_id']}_CH001",
            "document_id": records[0]["document_id"],
            "source": "sample.txt",
            "chunk_size": 2,
            "text": "one two",
        })
        self.assertEqual(records[1]["chunk_id"], f"{records[0]['document_id']}_CH002")
        logger.info("Chunk records matched expected content and identifiers")


if __name__ == "__main__":
    unittest.main()
