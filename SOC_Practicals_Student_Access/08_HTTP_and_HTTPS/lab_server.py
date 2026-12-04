"""Loopback-only HTTP/HTTPS training server. Python 3.6 or later."""
import argparse
import ssl
from http.server import BaseHTTPRequestHandler, HTTPServer

class DemoHandler(BaseHTTPRequestHandler):
    def reply(self, body, content_type):
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != '/demo-download.txt':
            self.send_error(404)
            return
        self.reply(b'Harmless SOC sample object. This is not an executable.\n', 'application/octet-stream')

    def do_POST(self):
        if self.path != '/demo':
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            self.send_error(400)
            return
        if length < 0 or length > 4096:
            self.send_error(413)
            return
        self.rfile.read(length)
        self.reply(b'Demo received\n', 'text/plain')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tls', action='store_true')
    args = parser.parse_args()
    port = 18443 if args.tls else 18080
    with HTTPServer(('127.0.0.1', port), DemoHandler) as server:
        if args.tls:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain('lab.crt', 'lab.key')
            server.socket = context.wrap_socket(server.socket, server_side=True)
        print('Listening on 127.0.0.1:{} (Ctrl+C to stop)'.format(port), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
