import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eos_coach import EOSVectorStore

class TestChunking(unittest.TestCase):
    def test_chunking_overlap_and_size(self):
        store = EOSVectorStore()
        text = """
        This is a sample text. """ * 2000
        chunks = store.chunk_text(text, chunk_size=500, overlap=100)
        # Ensure chunks are not empty
        self.assertTrue(len(chunks) > 0)
        # Ensure overlap behavior: consecutive chunks should share at least 50 chars
        if len(chunks) > 1:
            c0 = chunks[0]
            c1 = chunks[1]
            max_overlap = min(200, len(c0), len(c1))
            match_len = 0
            for L in range(max_overlap, 0, -1):
                if c0[-L:] == c1[:L]:
                    match_len = L
                    break
            self.assertTrue(match_len >= 50 or len(c0) < 50)

if __name__ == '__main__':
    unittest.main()
