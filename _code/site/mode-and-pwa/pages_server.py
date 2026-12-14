# 단계 G 시험용. GitHub Pages 처럼 Cache-Control 을 붙여 정적 파일을 낸다. check_mode_pwa.mjs 가 띄운다.
import sys, functools, http.server
port, directory, maxage = int(sys.argv[1]), sys.argv[2], sys.argv[3]
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', f'max-age={maxage}')
        super().end_headers()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(H, directory=directory)).serve_forever()
