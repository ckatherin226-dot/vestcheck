"""Local, credential-free HTTP smoke test."""
import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from siteguard.web_api import Handler

class HttpTests(unittest.TestCase):
    def test_demo_and_home(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}'
            with urllib.request.urlopen(base + '/') as response:
                self.assertIn(b'VestCheck', response.read())
            with urllib.request.urlopen(base + '/api/demo') as response:
                self.assertEqual(json.load(response)['mode'], 'demo')
            with urllib.request.urlopen(base + '/api/health') as response:
                self.assertIn('ready', json.load(response))
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
