import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tool import keys


class KeysTest(unittest.TestCase):
    def env_file(self, tmp, text):
        path = Path(tmp) / ".env"
        path.write_text(text, encoding="utf-8")
        return path

    def test_lines_of_the_file(self):
        text = "# a comment\n\nDROPBOX_CLIENT_ID=abc\nexport DROPBOX_CLIENT_SECRET=\"d e f\"\nDROPBOX_REFRESH_TOKEN='x=y'\nnot a line\n"
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {}, clear=True):
            path = self.env_file(tmp, text)
            self.assertEqual(keys.read_key("client_id", path), "abc")
            self.assertEqual(keys.read_key("client_secret", path), "d e f")
            self.assertEqual(keys.read_key("refresh_token", path), "x=y")

    def test_environment_wins(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"DROPBOX_CLIENT_ID": "from-env"}, clear=True):
            path = self.env_file(tmp, "DROPBOX_CLIENT_ID=from-file\n")
            self.assertEqual(keys.read_key("client_id", path), "from-env")

    def test_missing(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(keys.read_key("client_id", Path(tmp) / "nothing"))
            self.assertIsNone(keys.read_key("client_id", self.env_file(tmp, "DROPBOX_CLIENT_ID=\n")))


if __name__ == "__main__":
    unittest.main()
