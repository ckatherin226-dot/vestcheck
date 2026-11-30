"""Run the Python UI with a temporary database and no live AI call."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

class FrontendTests(unittest.TestCase):
    def test_sample(self):
        try:
            from streamlit.testing.v1 import AppTest
        except ImportError:
            self.fail('Streamlit must be installed from requirements.txt')
        from siteguard import database
        with tempfile.TemporaryDirectory() as folder, patch.object(database, 'DB', Path(folder)/'ui.sqlite3'), patch.dict(os.environ, {'OPENAI_API_KEY':''}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py')).run()
            self.assertFalse(app.exception)
            next(b for b in app.button if b.label == 'Try fictional sample').click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any('Potential PPE concern' in h.value for h in app.subheader))
            self.assertEqual(database.history(), [])
