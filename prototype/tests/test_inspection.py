import unittest, os, io, base64
from unittest.mock import patch
from PIL import Image
from siteguard.reporting import report
from siteguard.regulations import context
from siteguard.image_processing import normalize_image
from siteguard.inspection import analyze
from siteguard.errors import Problem

def obs(helmet='present',vest='present',quality='adequate'):
    return {'quality':quality,'scene_notes':'test','workers':[{'location':'left','helmet':helmet,'vest':vest,'notes':'test'}]}

def img():
    f=io.BytesIO()
    Image.new('RGB',(10,10)).save(f,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(f.getvalue()).decode()

class Tests(unittest.TestCase):
    def setUp(self): self.ctx=context({'head':'required','vest':'site'})
    def test_present(self): self.assertEqual(report(obs(),self.ctx)['summary']['observed'],1)
    def test_missing(self): self.assertEqual(report(obs(helmet='absent'),self.ctx)['summary']['flags'],1)
    def test_unclear(self): self.assertEqual(report(obs(vest='unclear'),self.ctx)['summary']['unclear'],1)
    def test_unknown_policy(self): self.assertEqual(report(obs(),context({}))['summary']['unclear'],1)
    def test_optional_vest(self): self.assertEqual(report(obs(vest='absent'),context({'head':'required','vest':'not_required'}))['summary']['flags'],0)
    def test_empty(self): self.assertIn('Needs',report({'quality':'adequate','workers':[]},self.ctx)['status'])
    def test_limited(self): self.assertEqual(report(obs(quality='limited'),self.ctx)['summary']['unclear'],1)
    def test_image(self): self.assertTrue(normalize_image(img()).startswith('data:image/jpeg;base64,'))
    def test_bad_image(self):
        with self.assertRaises(Problem): normalize_image('data:image/png;base64,notvalid')
    def test_no_key(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':''}):
            with self.assertRaises(Problem) as c: analyze({'consent':True,'image':img()})
            self.assertEqual(c.exception.status,503)
    def test_no_consent(self):
        with self.assertRaises(Problem): analyze({'image':img()})
    def test_malformed_observations(self):
        with self.assertRaises(Problem): report({'quality':'adequate','workers':[None]},self.ctx)

    def test_unusable_does_not_flag_or_clear(self):
        result = report(obs(helmet='absent', quality='unusable'), self.ctx)
        self.assertEqual(result['summary']['flags'], 0)
        self.assertEqual(result['summary']['unclear'], 1)
        self.assertEqual(result['workers'][0]['helmet'], 'unclear')
