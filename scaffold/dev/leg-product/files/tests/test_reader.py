import tempfile
import unittest
from pathlib import Path

from wordcount.reader import read_text


class ReadText(unittest.TestCase):
    def test_a_file_is_read_whole(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.txt"
            path.write_text("one two\n", encoding="utf-8")
            self.assertEqual(read_text(path), "one two\n")


if __name__ == "__main__":
    unittest.main()
