"""Simple static file server to serve frontend."""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 3000
FRONTEND_DIR = Path(__file__).parent.absolute()

os.chdir(FRONTEND_DIR)


class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_GET(self):
        if self.path == '/' or self.path.endswith('.html'):
            self.path = '/index.html'
        elif '.' not in self.path:
            self.path = '/index.html'
        
        try:
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
        except:
            self.path = '/index.html'
            return http.server.SimpleHTTPRequestHandler.do_GET(self)


if __name__ == '__main__':
    with socketserver.TCPServer(('', PORT), MyHTTPRequestHandler) as httpd:
        print(f'Frontend server running on http://localhost:{PORT}')
        print(f'Serving from: {FRONTEND_DIR}')
        print(f'Backend API: http://127.0.0.1:8000')
        print()
        print('Press Ctrl+C to stop')
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\nServer stopped')
