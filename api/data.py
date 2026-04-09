"""
Vercel Serverless Function - 치지직 버츄얼 트렌드 데이터 API
/api/data 엔드포인트로 Notion DB에서 최신 방송/키워드 데이터를 조회합니다.
"""

import os
import json
from http.server import BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError
from datetime import datetime


# ============================================================================
# 설정 / Configuration
# ============================================================================

NOTION_API_KEY = os.environ.get("NOTION_API_KEY", "")
NOTION_API_VERSION = "2022-06-28"
NOTION_API_URL = "https://api.notion.com/v1"

KEYWORDS_DB_ID = "a7e10f4bd05c4ef2962f73bdefa2b330"
BROADCASTS_DB_ID = "dcf381e084e44b128a3731948ce92d5d"

# 소속사 한글 -> 영문 키 매핑
AGENCY_KEY_MAP = {
    "스텔라이브": "stellive",
    "이세계아이돌": "isekaiidol",
    "카론": "karon",
    "그림프로덕션": "grimpro",
    "AESTHER": "aesther",
    "개인세": "independent",
}


# ============================================================================
# Notion API 호출 / Notion API Calls
# ============================================================================

def notion_request(method, path, body=None):
    """Notion API 요청 헬퍼"""
    url = f"{NOTION_API_URL}{path}"
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": NOTION_API_VERSION,
        "Content-Type": "application/json",
    }

    data = json.dumps(body).encode("utf-8") if body else None
    req = Request(url, data=data, headers=headers, method=method)

    try:
        with urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except URLError as e:
        print(f"Notion API error: {e}")
        return None


def query_database(database_id, sorts=None, page_size=100):
    """Notion 데이터베이스 전체 조회"""
    body = {"page_size": page_size}
    if sorts:
        body["sorts"] = sorts

    result = notion_request("POST", f"/databases/{database_id}/query", body)
    if result and "results" in result:
        return result["results"]
    return []


# ============================================================================
# 데이터 파싱 / Data Parsing
# ============================================================================

def extract_text(prop, prop_type="rich_text"):
    """Notion 텍스트 속성에서 문자열 추출"""
    if prop_type == "title":
        items = prop.get("title", [])
    else:
        items = prop.get("rich_text", [])

    if items and len(items) > 0:
        return items[0].get("text", {}).get("content", "")
    return ""


def extract_number(prop):
    """Notion 숫자 속성 추출"""
    return prop.get("number", 0) or 0


def extract_select(prop):
    """Notion select 속성 추출"""
    sel = prop.get("select")
    if sel:
        return sel.get("name", "")
    return ""


def extract_url(prop):
    """Notion URL 속성 추출"""
    return prop.get("url", "") or ""


def parse_broadcasts(records):
    """방송 DB 레코드를 대시보드 형식으로 변환"""
    streams = []
    for i, record in enumerate(records):
        props = record.get("properties", {})

        title = extract_text(props.get("방송 제목", {}), "title")
        streamer = extract_text(props.get("스트리머", {}))
        channel_id = extract_text(props.get("채널ID", {}))
        viewers = extract_number(props.get("시청자 수", {}))
        category = extract_text(props.get("카테고리", {}))
        thumbnail_url = extract_url(props.get("썸네일 URL", {}))
        live_url = extract_url(props.get("방송 URL", {}))
        agency_kr = extract_select(props.get("소속사", {}))
        agency_key = AGENCY_KEY_MAP.get(agency_kr, "independent")

        # 빈 제목이나 삭제 대상 스킵
        if not title or title.startswith("[삭제"):
            continue

        streams.append({
            "id": i + 1,
            "title": title,
            "streamer": streamer,
            "viewers": viewers,
            "game": category,
            "agency": agency_key,
            "channelId": channel_id,
            "thumbnailUrl": thumbnail_url,
            "liveUrl": live_url or (f"https://chzzk.naver.com/live/{channel_id}" if channel_id else ""),
        })

    # 시청자 수 내림차순 정렬
    streams.sort(key=lambda x: x["viewers"], reverse=True)
    return streams


def parse_keywords(records):
    """키워드 DB 레코드를 대시보드 형식으로 변환"""
    keywords = []
    for i, record in enumerate(records):
        props = record.get("properties", {})

        name = extract_text(props.get("버츄얼 키워드", {}), "title")
        mentions = extract_number(props.get("언급 횟수", {}))
        trend = extract_select(props.get("트렌드", {}))
        related_streamers = extract_number(props.get("관련 스트리머 수", {}))
        agency_kr = extract_select(props.get("카테고리", {}))
        agency_key = AGENCY_KEY_MAP.get(agency_kr, "independent")

        if not name:
            continue

        keywords.append({
            "id": i + 1,
            "name": name,
            "mentions": int(mentions),
            "trend": trend or "유지",
            "agency": agency_key,
            "relatedStreamers": int(related_streamers),
        })

    # 언급 횟수 내림차순 정렬
    keywords.sort(key=lambda x: x["mentions"], reverse=True)
    return keywords[:20]  # 상위 20개


# ============================================================================
# HTTP 핸들러 / HTTP Handler
# ============================================================================

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            # API 키 확인
            if not NOTION_API_KEY:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "error": "NOTION_API_KEY 환경 변수가 설정되지 않았습니다."
                }, ensure_ascii=False).encode("utf-8"))
                return

            # Notion DB 조회
            broadcast_records = query_database(
                BROADCASTS_DB_ID,
                sorts=[{"property": "수집 시간", "direction": "descending"}]
            )
            keyword_records = query_database(
                KEYWORDS_DB_ID,
                sorts=[{"property": "언급 횟수", "direction": "descending"}]
            )

            # 데이터 파싱
            streams = parse_broadcasts(broadcast_records)
            keywords = parse_keywords(keyword_records)

            # 응답 JSON 구성
            response_data = {
                "lastUpdated": datetime.utcnow().isoformat() + "Z",
                "streams": streams,
                "keywords": keywords,
                "stats": {
                    "totalStreams": len(streams),
                    "totalViewers": sum(s["viewers"] for s in streams),
                    "totalKeywords": len(keywords),
                }
            }

            # 응답 전송
            body = json.dumps(response_data, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "s-maxage=30, stale-while-revalidate=60")
            self.end_headers()
            self.wfile.write(body)

        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({
                "error": str(e)
            }, ensure_ascii=False).encode("utf-8"))
