import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from siteguard import database, inspection
from siteguard.demo import sample_report
from siteguard.reporting import export_json
from tests.test_inspection import img, obs

class ModuleTests(unittest.TestCase):
    def test_demo_is_explicit(self):
        result = sample_report()
        self.assertEqual(result['mode'], 'demo')
        self.assertEqual(result['summary']['flags'], 2)
        self.assertIn(b'fictional', export_json(result))

    def test_pipeline_and_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(database, 'DB', Path(folder) / 'test.sqlite3'), patch.object(inspection, 'detect_ppe', return_value=obs(helmet='absent')) as detect:
                database.init()
                result = inspection.analyze({'image': img(), 'consent': True, 'head': 'required', 'vest': 'site'})
                detect.assert_called_once()
                self.assertEqual(result['summary']['flags'], 1)
                self.assertEqual(database.history()[0]['id'], result['id'])

    def test_failed_ai_not_saved(self):
        from siteguard.errors import Problem
        with patch.object(inspection, 'detect_ppe', side_effect=Problem('Unavailable', 502)), patch.object(inspection, 'save') as save:
            with self.assertRaises(Problem):
                inspection.analyze({'image': img(), 'consent': True})
            save.assert_not_called()

    def test_review_and_exports(self):
        from siteguard.pdf_export import export_pdf
        from siteguard.errors import Problem
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(database, 'DB', Path(folder)/'review.sqlite3'), patch.object(inspection, 'detect_ppe', return_value=obs(helmet='absent')):
                database.init()
                result = inspection.analyze({'image': img(), 'consent': True, 'head': 'required', 'vest': 'site'})
                database.record_review(result['id'], 'Concern confirmed', 'Supervisor checked <helmet>.')
                database.record_review(result['id'], 'Further action needed', 'Follow up tomorrow.')
                reviews = database.get_reviews(result['id'])
                self.assertEqual(len(reviews), 2)
                self.assertEqual(database.history()[0], result)
                self.assertTrue(export_pdf(dict(result, reviews=reviews)).startswith(b'%PDF'))
                self.assertIn(b'Concern confirmed', export_json(dict(result, reviews=reviews)))
                with self.assertRaises(Problem):
                    database.record_review('DEMO', 'Concern confirmed', 'Not a real report.')
                with self.assertRaises(Problem):
                    database.record_review(result['id'], 'Concern confirmed', ' ')
                with self.assertRaises(Problem):
                    database.save(sample_report())
