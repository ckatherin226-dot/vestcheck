"""Alternative local HTTP interface. Never expose this server publicly."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .config import ROOT, MAX, MODEL
from .database import init, history
from .inspection import analyze
from .demo import sample_report
from .errors import Problem

class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == '/':
            body = (ROOT / 'web' / 'index.html').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == '/api/health':
            self.send_json({'ready': bool(os.environ.get('OPENAI_API_KEY')), 'model': MODEL})
        elif self.path == '/api/demo':
            self.send_json(sample_report())
        elif self.path == '/api/history':
            self.send_json(history())
        else:
            self.send_json({'error': 'Not found'}, 404)
    def do_POST(self):
        if self.path != '/api/analyze':
            return self.send_json({'error': 'Not found'}, 404)
        origin, host = self.headers.get('Origin'), self.headers.get('Host')
        if origin and origin not in ('http://' + str(host), 'https://' + str(host)):
            return self.send_json({'error': 'Origin not allowed'}, 403)
        try:
            if self.headers.get_content_type() != 'application/json':
                raise Problem('Expected JSON.', 415)
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX:
                raise Problem('Invalid request size.', 413)
            self.send_json(analyze(json.loads(self.rfile.read(length))))
        except Problem as exc:
            self.send_json({'error': exc.message}, exc.status)
        except (ValueError, TypeError, AttributeError):
            self.send_json({'error': 'Invalid request'}, 400)
        except Exception:
            self.send_json({'error': 'Server error; no safety result is available.'}, 500)

def main():
    init()
    port = int(os.environ.get('PORT', '8000'))
    print(f'VestCheck: http://127.0.0.1:{port}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
