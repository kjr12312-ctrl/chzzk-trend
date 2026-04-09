"""
치지직 버츄얼 트렌드 - 로컬 웹 서버
Chzzk VTuber Trend - Local Web Server

대시보드와 data.json을 서빙하는 간단한 HTTP 서버입니다.

사용법:
    python server.py              # 기본 포트 8080
    python server.py --port 3000  # 커스텀 포트
"""

import http.server
import socketserver
import os
import sys
import argparse
import json
from datetime import datetime


class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    """대시보드용 커스텀 HTTP 핸들러"""

    def __init__(self, *args, directory=None, **kwargs):
        # 서버 디렉토리를 스크립트 위치로 설정
        if directory is None:
            directory = os.path.dirname(os.path.abspath(__file__))
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        # 루트 경로면 dashboard.html 서빙
        if self.path == '/' or self.path == '':
            self.path = '/dashboard.html'
        return super().do_GET()

    def end_headers(self):
        # CORS 헤더 추가 (개발용)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def log_message(self, format, *args):
        # 깔끔한 로그 출력
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"[{timestamp}] {args[0]}")


def main():
    parser = argparse.ArgumentParser(description="치지직 버츄얼 트렌드 대시보드 서버")
    parser.add_argument('--port', type=int, default=8080, help='서버 포트 (기본: 8080)')
    args = parser.parse_args()

    port = args.port
    server_dir = os.path.dirname(os.path.abspath(__file__))

    # data.json 존재 확인
    data_path = os.path.join(server_dir, 'data.json')
    if not os.path.exists(data_path):
        print("=" * 60)
        print("[!] data.json이 없습니다.")
        print("    먼저 collector.py를 실행하여 데이터를 수집하세요:")
        print("    python collector.py")
        print("=" * 60)
        print()

    print("=" * 60)
    print("  치지직 버츄얼 트렌드 대시보드 서버")
    print("=" * 60)
    print(f"  대시보드:  http://localhost:{port}")
    print(f"  데이터:    http://localhost:{port}/data.json")
    print(f"  서버 경로: {server_dir}")
    print("=" * 60)
    print("  종료하려면 Ctrl+C를 누르세요")
    print("=" * 60)
    print()

    handler = DashboardHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        httpd.allow_reuse_address = True
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n서버를 종료합니다.")
            httpd.shutdown()


if __name__ == "__main__":
    main()
