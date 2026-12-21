"""STT 모킹 서버.

실제 STT 모델 API 대신 사용함. 어떤 음성을 받아도 미리 만들어 둔 인식 결과
(stt_mock_response.json, media/testob/sample_call.wav 에 맞춘 내용)를 돌려줌.

    python tools/mock_stt.py
"""
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

RESPONSE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stt_mock_response.json')

with open(RESPONSE_PATH, 'rb') as f:
    RESPONSE = f.read()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length', 0)))
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(RESPONSE)))
        self.end_headers()
        self.wfile.write(RESPONSE)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    HTTPServer(('127.0.0.1', 9000), Handler).serve_forever()
