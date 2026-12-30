"""The PS5 version in the PC's browser (after build.py): python tools/serve.py, then http://localhost:8099/game/BigRedRacing.html"""
import http.server
from pathlib import Path
D = Path(__file__).resolve().parent.parent / 'dist'
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a): super().__init__(*a, directory=str(D / 'PPSA91995' / 'runtime'))
    def translate_path(self, p):
        if p.startswith('/bigred/'): self.directory = str(D)
        return super().translate_path(p)
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def log_message(self, *a): pass
print('http://localhost:8099/game/BigRedRacing.html  (Ctrl+C to stop)', flush=True)
http.server.ThreadingHTTPServer(('127.0.0.1', 8099), H).serve_forever()
