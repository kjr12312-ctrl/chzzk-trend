#!/usr/bin/env python3
"""
Chzzk VTuber 트렌드 수집기 - Chzzk에서 VTuber 라이브 스트림 데이터를 수집하고 Notion에 저장
Chzzk VTuber Trend Collector - Collects VTuber live stream data from Chzzk and stores keywords in Notion
"""

import os
import sys
import logging
import argparse
import requests
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from collections import Counter
import json
from dotenv import load_dotenv

# 설정 import / Import configuration
from config import (
    NOTION_API_KEY,
    NOTION_API_URL,
    NOTION_API_VERSION,
    KEYWORDS_DB_ID,
    BROADCASTS_DB_ID,
    VTUBER_DATABASE,
    CHZZK_SEARCH_CHANNELS_API,
    CHZZK_LIVE_DETAIL_API,
    CHZZK_SEARCH_LIVES_API,
    HTTP_TIMEOUT,
    HTTP_RETRY_COUNT,
    KOREAN_STOPWORDS,
    GAME_KEYWORDS,
    VTUBER_ACTIVITY_KEYWORDS,
)

# ============================================================================
# 로깅 설정 / Logging Configuration
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("chzzk_vtuber_collector.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# HTTP 헤더 / HTTP Headers
# ============================================================================

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

# ============================================================================
# 전역 설정 / Global Settings
# ============================================================================

DRY_RUN = False  # --dry-run 플래그로 설정됨


# ============================================================================
# 유틸리티 함수 / Utility Functions
# ============================================================================

def clean_keyword(keyword: str) -> str:
    """
    키워드 정제 - 좌우 공백 제거 및 빈 문자열 필터링
    Clean keyword - strip whitespace and filter empty strings
    """
    return keyword.strip()


def is_stopword(word: str) -> bool:
    """
    불용어 확인 - 단어가 불용어 목록에 포함되어 있는지 확인
    Check if word is a stopword
    """
    return word.lower() in KOREAN_STOPWORDS


def extract_keywords_from_title(title: str) -> List[str]:
    """
    제목에서 키워드 추출 - 공백으로 분리하고 불용어 제거
    Extract keywords from stream title

    Args:
        title: 스트림 제목 / Stream title

    Returns:
        정제된 키워드 리스트 / List of cleaned keywords
    """
    if not title:
        return []

    # 공백으로 분리
    words = title.split()

    # 불용어 제거, 짧은 단어 제거 (1-2글자), 특수문자만 있는 단어 제거
    keywords = []
    for word in words:
        cleaned = clean_keyword(word)

        # 너무 짧거나 비어있거나 불용어라면 스킵
        if len(cleaned) < 2 or is_stopword(cleaned):
            continue

        # 특수문자만 있는지 확인
        if not any(c.isalnum() for c in cleaned):
            continue

        keywords.append(cleaned)

    return keywords


def categorize_keyword(keyword: str, vtuber_name: str = "") -> str:
    """
    키워드 분류 - VTuber 활동/게임/이슈 등으로 분류
    Categorize keyword into: 게임 (game), VTuber활동, 이슈 (issue), or 기타 (other)

    Args:
        keyword: 분류할 키워드 / Keyword to categorize
        vtuber_name: VTuber 이름 / VTuber name for context

    Returns:
        분류 결과 / Category string
    """
    keyword_lower = keyword.lower()

    # VTuber 활동 키워드 확인
    if keyword_lower in VTUBER_ACTIVITY_KEYWORDS or any(
        activity in keyword_lower for activity in ["노래", "게임", "채팅", "잡담", "콜라보"]
    ):
        return "VTuber활동"

    # 게임 키워드 확인
    if keyword_lower in GAME_KEYWORDS or any(
        game in keyword_lower for game in ["롤", "발로", "스타", "디아", "오버", "던파", "로아"]
    ):
        return "게임"

    return "기타"


def resolve_vtuber_name(name_variant: str) -> Optional[str]:
    """
    VTuber 이름 정규화 - 대체 이름을 정식 이름으로 변환
    Normalize VTuber name - convert alternate names to canonical names

    Args:
        name_variant: VTuber 이름 (다양한 형식) / VTuber name (various formats)

    Returns:
        정규화된 VTuber 이름 또는 None / Canonical VTuber name or None
    """
    # 정확한 일치 확인
    if name_variant in VTUBER_DATABASE:
        return name_variant

    # 소문자로 비교하여 확인
    name_lower = name_variant.lower()
    for vtuber in VTUBER_DATABASE.keys():
        if vtuber.lower() == name_lower:
            return vtuber

    return None


# ============================================================================
# Chzzk API 함수 / Chzzk API Functions
# ============================================================================

def search_vtuber_channel(vtuber_name: str) -> Optional[Dict]:
    """
    Chzzk에서 VTuber 채널 검색
    Search for VTuber channel on Chzzk

    Args:
        vtuber_name: VTuber 이름 / VTuber name

    Returns:
        채널 정보 또는 None / Channel info or None
    """
    try:
        params = {
            "keyword": vtuber_name,
            "offset": 0,
            "size": 5
        }

        logger.debug(f"Chzzk 채널 검색 중 / Searching Chzzk for: {vtuber_name}")
        response = requests.get(
            CHZZK_SEARCH_CHANNELS_API,
            params=params,
            headers=HEADERS,
            timeout=HTTP_TIMEOUT
        )
        response.raise_for_status()

        data = response.json()
        channels = data.get("content", [])

        if channels:
            # 첫 번째 결과 반환 (정확도 순서로 정렬)
            return channels[0]
        else:
            logger.debug(f"채널을 찾을 수 없음 / Channel not found: {vtuber_name}")
            return None

    except requests.exceptions.RequestException as e:
        logger.warning(f"Chzzk 채널 검색 실패 / Failed to search channel {vtuber_name}: {str(e)}")
        return None
    except json.JSONDecodeError as e:
        logger.warning(f"JSON 파싱 실패 / Failed to parse JSON: {str(e)}")
        return None


def get_live_detail(channel_id: str) -> Optional[Dict]:
    """
    Chzzk에서 채널의 라이브 정보 조회
    Get live detail information for a channel

    Args:
        channel_id: 채널 ID / Channel ID

    Returns:
        라이브 정보 또는 None / Live detail or None
    """
    try:
        url = CHZZK_LIVE_DETAIL_API.format(channelId=channel_id)
        logger.debug(f"라이브 정보 조회 중 / Getting live detail for: {channel_id}")

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=HTTP_TIMEOUT
        )
        response.raise_for_status()

        data = response.json()
        content = data.get("content")

        # 디버그: live-detail 응답 구조 확인 (항상 출력)
        logger.info(f"[DEBUG] live-detail response type: {type(content)}, truthy: {bool(content)}")
        if content is None:
            logger.info(f"[DEBUG] content is None")
        elif isinstance(content, dict):
            logger.info(f"[DEBUG] live-detail keys: {list(content.keys())[:15]}")
            status = content.get("status", "N/A")
            logger.info(f"[DEBUG] status={status}, liveTitle={content.get('liveTitle', 'N/A')}")
        else:
            logger.info(f"[DEBUG] content value: {str(content)[:200]}")

        return content

    except requests.exceptions.RequestException as e:
        logger.debug(f"라이브 정보 조회 실패 / Failed to get live detail for {channel_id}: {str(e)}")
        return None


def search_vtuber_lives(vtuber_name: str) -> List[Dict]:
    """
    Chzzk에서 VTuber 라이브 스트림 검색
    Search for VTuber live streams on Chzzk

    Args:
        vtuber_name: VTuber 이름 / VTuber name

    Returns:
        라이브 스트림 리스트 / List of live streams
    """
    try:
        params = {
            "keyword": vtuber_name,
            "offset": 0,
            "size": 5
        }

        logger.debug(f"VTuber 라이브 검색 중 / Searching VTuber lives: {vtuber_name}")
        response = requests.get(
            CHZZK_SEARCH_LIVES_API,
            params=params,
            headers=HEADERS,
            timeout=HTTP_TIMEOUT
        )
        response.raise_for_status()

        data = response.json()

        # Chzzk API 응답 구조 파싱 - content 안에 data가 있을 수 있음
        content = data.get("content", {})

        # content가 dict이면 내부 data/lives 리스트를 추출
        if isinstance(content, dict):
            lives = content.get("data", content.get("lives", []))
            if isinstance(lives, list):
                # 리스트 내 항목이 dict인지 확인
                lives = [item for item in lives if isinstance(item, dict)]
            else:
                lives = []
        elif isinstance(content, list):
            lives = [item for item in content if isinstance(item, dict)]
        else:
            lives = []

        logger.info(f"{vtuber_name}의 라이브 {len(lives)}개 발견 / Found {len(lives)} lives for {vtuber_name}")

        # 디버그: 응답 구조를 상세히 로깅
        if lives:
            logger.info(f"[DEBUG] 라이브 데이터 샘플 키: {list(lives[0].keys()) if isinstance(lives[0], dict) else type(lives[0])}")
            # 첫 번째 항목의 주요 값 출력
            first = lives[0]
            if isinstance(first, dict):
                for key in list(first.keys())[:15]:
                    val = first[key]
                    if isinstance(val, dict):
                        logger.info(f"[DEBUG]   {key}: (dict) keys={list(val.keys())[:10]}")
                    elif isinstance(val, str) and len(val) > 100:
                        logger.info(f"[DEBUG]   {key}: {val[:100]}...")
                    else:
                        logger.info(f"[DEBUG]   {key}: {val}")
        elif content:
            logger.info(f"[DEBUG] content 타입: {type(content)}")
            if isinstance(content, dict):
                logger.info(f"[DEBUG] content 키: {list(content.keys())}")

        return lives

    except requests.exceptions.RequestException as e:
        logger.warning(f"라이브 검색 실패 / Failed to search lives for {vtuber_name}: {str(e)}")
        return []


def fetch_all_vtuber_lives() -> List[Dict]:
    """
    모든 등록된 VTuber의 라이브 스트림 검색
    채널 ID가 있으면 직접 조회, 없으면 검색 API 사용
    Fetch live streams for all registered VTubers
    Uses channel ID direct lookup if available, falls back to search API

    Returns:
        모든 라이브 스트림 / List of all live streams
    """
    all_lives = []
    vtuber_count = 0
    total_vtubers = len(VTUBER_DATABASE)

    for vtuber_name, vtuber_info in VTUBER_DATABASE.items():
        vtuber_count += 1
        agency = vtuber_info["agency"]
        channel_id = vtuber_info.get("channel_id")

        logger.info(f"[{vtuber_count}/{total_vtubers}] {vtuber_name} ({agency}) 조회 중")

        if channel_id:
            # 채널 ID로 직접 라이브 상태 조회 (더 정확함)
            live_detail = get_live_detail(channel_id)
            if live_detail and isinstance(live_detail, dict):
                status = live_detail.get("status", "")
                if status == "OPEN":
                    # 직접 조회 결과를 검색 API 형식과 호환되게 변환
                    viewers = live_detail.get("concurrentUserCount", 0)
                    title = live_detail.get("liveTitle", "")
                    category_value = live_detail.get("liveCategoryValue", live_detail.get("categoryType", ""))
                    live_entry = {
                        "live": {
                            "liveTitle": title,
                            "liveImageUrl": live_detail.get("liveImageUrl", ""),
                            "concurrentUserCount": viewers,
                            "categoryType": live_detail.get("categoryType", ""),
                            "categoryName": category_value,
                            "openDate": live_detail.get("openDate", ""),
                            "liveId": live_detail.get("liveId", ""),
                            "tags": live_detail.get("tags", []),
                        },
                        "channel": {
                            "channelId": channel_id,
                            "channelName": live_detail.get("channel", {}).get("channelName", vtuber_name) if isinstance(live_detail.get("channel"), dict) else vtuber_name,
                        },
                        "vtuber_name": vtuber_name,
                        "agency": agency,
                    }
                    all_lives.append(live_entry)
                    logger.info(f"  [LIVE] {vtuber_name} 방송 중! [{title}] 시청자: {viewers}명")
                else:
                    logger.info(f"  - {vtuber_name} 오프라인 (status: {status or 'CLOSE'})")
            else:
                logger.info(f"  - {vtuber_name} 오프라인")
        else:
            # 채널 ID가 없으면 검색 API로 폴백
            logger.info(f"  [!] 채널 ID 없음, 검색 API 사용 / No channel ID, using search API")
            lives = search_vtuber_lives(vtuber_name)
            for live in lives:
                live["vtuber_name"] = vtuber_name
                live["agency"] = agency
                all_lives.append(live)

    logger.info(f"총 {len(all_lives)}개의 라이브 발견 / Found {len(all_lives)} total lives")
    return all_lives


def parse_live_data(live: Dict) -> Dict:
    """
    라이브 데이터 파싱 - 필요한 필드만 추출
    Parse live stream data and extract relevant fields

    Args:
        live: 원본 라이브 데이터 / Raw live data

    Returns:
        파싱된 라이브 정보 / Parsed live info dictionary
    """
    # Chzzk API 응답은 {live: {...}, channel: {...}} 구조
    live_data = live.get("live", {}) if isinstance(live.get("live"), dict) else {}
    channel_data = live.get("channel", {}) if isinstance(live.get("channel"), dict) else {}

    parsed = {
        "title": live_data.get("liveTitle", live.get("liveTitle", "제목없음")),
        "channel_id": channel_data.get("channelId", live.get("channelId", "")),
        "streamer_name": channel_data.get("channelName", live.get("channelName", "")),
        "concurrent_user_count": live_data.get("concurrentUserCount", live.get("concurrentUserCount", 0)),
        "category": live_data.get("categoryType", live.get("categoryType", "기타")),
        "category_name": live_data.get("categoryName", live.get("categoryName", "기타")),
        "thumbnail_url": live_data.get("liveImageUrl", live.get("liveImageUrl", "")),
        "live_url": f"https://chzzk.naver.com/live/{channel_data.get('channelId', '')}" if channel_data.get('channelId') else "",
        "vtuber_name": live.get("vtuber_name", ""),
        "agency": live.get("agency", "")
    }

    return parsed


# ============================================================================
# Notion API 함수 / Notion API Functions
# ============================================================================

def get_notion_headers() -> Dict:
    """
    Notion API 요청 헤더 생성
    Create headers for Notion API requests

    Returns:
        Notion API 헤더 / Notion API headers
    """
    if not NOTION_API_KEY:
        raise ValueError("NOTION_API_KEY 환경 변수가 설정되지 않았습니다 / NOTION_API_KEY environment variable not set")

    return {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": NOTION_API_VERSION,
        "Content-Type": "application/json"
    }


def query_notion_database(database_id: str, filter_query: Dict = None) -> List[Dict]:
    """
    Notion 데이터베이스 쿼리 - 기존 레코드 조회
    Query Notion database to fetch existing records

    Args:
        database_id: 데이터베이스 ID / Database ID
        filter_query: 필터 쿼리 / Filter query (optional)

    Returns:
        쿼리 결과 / List of database records
    """
    try:
        url = f"{NOTION_API_URL}/databases/{database_id}/query"
        headers = get_notion_headers()

        payload = {}
        if filter_query:
            payload["filter"] = filter_query

        logger.debug(f"Notion 데이터베이스 쿼리 중 / Querying Notion database: {database_id}")
        response = requests.post(url, json=payload, headers=headers, timeout=HTTP_TIMEOUT)
        response.raise_for_status()

        data = response.json()
        results = data.get("results", [])
        logger.debug(f"쿼리 결과: {len(results)}개 / Query returned {len(results)} records")

        return results

    except requests.exceptions.RequestException as e:
        logger.error(f"Notion 데이터베이스 쿼리 실패 / Failed to query database: {str(e)}")
        return []


def add_page_to_notion(database_id: str, properties: Dict) -> bool:
    """
    Notion 데이터베이스에 새로운 페이지 추가
    Add a new page to Notion database

    Args:
        database_id: 데이터베이스 ID / Database ID
        properties: 페이지 속성 / Page properties

    Returns:
        성공 여부 / Success flag
    """
    if DRY_RUN:
        logger.info(f"[DRY RUN] Notion 페이지 생성 예정 / [DRY RUN] Would create page in database: {database_id}")
        logger.debug(f"[DRY RUN] 페이로드 / Properties: {json.dumps(properties, ensure_ascii=False)}")
        return True

    try:
        url = f"{NOTION_API_URL}/pages"
        headers = get_notion_headers()

        payload = {
            "parent": {"database_id": database_id},
            "properties": properties
        }

        logger.debug(f"Notion 페이지 생성 중 / Creating page in database: {database_id}")
        response = requests.post(url, json=payload, headers=headers, timeout=HTTP_TIMEOUT)
        response.raise_for_status()

        logger.info(f"Notion 페이지 생성 성공 / Page created successfully")
        return True

    except requests.exceptions.RequestException as e:
        logger.error(f"Notion 페이지 생성 실패 / Failed to create page: {str(e)}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            logger.error(f"응답 본문 / Response body: {e.response.text}")
        return False


def update_notion_page(page_id: str, properties: Dict) -> bool:
    """
    Notion 페이지 속성 업데이트
    Update existing Notion page properties

    Args:
        page_id: 페이지 ID / Page ID
        properties: 업데이트할 속성 / Properties to update

    Returns:
        성공 여부 / Success flag
    """
    if DRY_RUN:
        logger.info(f"[DRY RUN] Notion 페이지 업데이트 예정 / [DRY RUN] Would update page: {page_id}")
        return True

    try:
        url = f"{NOTION_API_URL}/pages/{page_id}"
        headers = get_notion_headers()

        payload = {"properties": properties}

        logger.debug(f"Notion 페이지 업데이트 중 / Updating page: {page_id}")
        response = requests.patch(url, json=payload, headers=headers, timeout=HTTP_TIMEOUT)
        response.raise_for_status()

        logger.info(f"Notion 페이지 업데이트 성공 / Page updated successfully")
        return True

    except requests.exceptions.RequestException as e:
        logger.error(f"Notion 페이지 업데이트 실패 / Failed to update page: {str(e)}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            logger.error(f"응답 본문 / Response body: {e.response.text}")
        return False


# ============================================================================
# 키워드 처리 / Keyword Processing
# ============================================================================

def process_keywords(lives: List[Dict]) -> Tuple[Dict[str, int], Dict[str, int], Dict[str, str]]:
    """
    라이브 제목에서 키워드 추출 및 빈도 계산
    Extract and count keywords from live stream titles

    Args:
        lives: 라이브 스트림 정보 리스트 / List of live stream data

    Returns:
        (키워드 빈도 딕셔너리, 키워드-스트리머 맵, 키워드-소속사 맵)
        (keyword frequency dict, keyword-streamer count map, keyword-agency map)
    """
    all_keywords = []
    keyword_to_streamer_count = {}
    keyword_to_agency = {}

    for live in lives:
        parsed = parse_live_data(live)
        title = parsed.get("title", "")
        vtuber_name = parsed.get("vtuber_name", "")
        agency = parsed.get("agency", "")

        # 제목에서 키워드 추출
        keywords = extract_keywords_from_title(title)

        # 키워드별 스트리머 수 카운트
        for keyword in set(keywords):  # set으로 중복 제거
            if keyword not in keyword_to_streamer_count:
                keyword_to_streamer_count[keyword] = 0
            keyword_to_streamer_count[keyword] += 1

            # 소속사 정보 저장
            if keyword not in keyword_to_agency:
                keyword_to_agency[keyword] = agency

        all_keywords.extend(keywords)

    # 키워드 빈도 계산
    keyword_frequency = dict(Counter(all_keywords))

    logger.info(f"추출된 고유 키워드 수 / Unique keywords extracted: {len(keyword_frequency)}")

    # 빈도가 높은 상위 키워드 로깅
    top_keywords = sorted(keyword_frequency.items(), key=lambda x: x[1], reverse=True)[:10]
    if top_keywords:
        logger.info("상위 10개 키워드 / Top 10 keywords:")
        for keyword, count in top_keywords:
            logger.info(f"  - {keyword}: {count}회 / {count} times")

    return keyword_frequency, keyword_to_streamer_count, keyword_to_agency


# ============================================================================
# Notion 저장 함수 / Notion Save Functions
# ============================================================================

def save_broadcasts_to_notion(lives: List[Dict]) -> int:
    """
    방송 정보를 Notion 방송 DB에 저장
    Save broadcast information to Notion broadcasts database

    Args:
        lives: 라이브 스트림 정보 리스트 / List of live stream data

    Returns:
        저장된 방송 수 / Number of saved broadcasts
    """
    logger.info(f"Notion에 {len(lives)}개 방송 정보 저장 시작 / Starting to save {len(lives)} broadcasts to Notion")

    # 기존 방송 데이터 조회 (중복 방지)
    existing_broadcasts = query_notion_database(BROADCASTS_DB_ID)
    existing_channel_ids = set()

    for record in existing_broadcasts:
        props = record.get("properties", {})
        channel_id_prop = props.get("채널ID", {}).get("rich_text", [])
        if channel_id_prop:
            existing_channel_ids.add(channel_id_prop[0].get("text", {}).get("content", ""))

    logger.info(f"기존 채널 수 / Existing channels: {len(existing_channel_ids)}")

    # 새로운 방송 정보 저장
    saved_count = 0
    skipped_count = 0

    for parsed in lives:
        channel_id = parsed.get("channel_id", "")

        # 중복 확인
        if channel_id and channel_id in existing_channel_ids:
            skipped_count += 1
            continue

        # Notion 페이지 속성 생성
        properties = {
            "방송 제목": {
                "title": [
                    {
                        "text": {
                            "content": parsed.get("title", "")[:100]  # Notion 제한
                        }
                    }
                ]
            },
            "스트리머": {
                "rich_text": [
                    {
                        "text": {
                            "content": parsed.get("vtuber_name", "")
                        }
                    }
                ]
            },
            "채널ID": {
                "rich_text": [
                    {
                        "text": {
                            "content": channel_id
                        }
                    }
                ]
            },
            "시청자 수": {
                "number": parsed.get("concurrent_user_count", 0)
            },
            "카테고리": {
                "rich_text": [
                    {
                        "text": {
                            "content": parsed.get("category_name", parsed.get("category", ""))
                        }
                    }
                ]
            },
            "썸네일 URL": {
                "url": parsed.get("thumbnail_url") or None
            },
            "방송 URL": {
                "url": parsed.get("live_url") or None
            },
            "소속사": {
                "select": {
                    "name": parsed.get("agency", "개인세")
                }
            }
        }

        # Notion에 추가
        if add_page_to_notion(BROADCASTS_DB_ID, properties):
            saved_count += 1

    logger.info(f"저장된 방송 정보 / Saved {saved_count} new broadcasts, skipped {skipped_count} duplicates")
    return saved_count


def save_keywords_to_notion(
    keyword_frequency: Dict[str, int],
    keyword_to_streamer_count: Dict[str, int],
    keyword_to_agency: Dict[str, str]
) -> Tuple[int, int]:
    """
    키워드를 Notion 키워드 DB에 저장 또는 업데이트
    Save or update keywords in Notion keywords database

    Args:
        keyword_frequency: 키워드별 언급 횟수 / Keyword frequency
        keyword_to_streamer_count: 키워드별 관련 스트리머 수 / Related streamer count per keyword
        keyword_to_agency: 키워드의 소속사 정보 / Agency information per keyword

    Returns:
        (생성된 키워드 수, 업데이트된 키워드 수)
        (created count, updated count)
    """
    logger.info(f"Notion에 {len(keyword_frequency)}개 키워드 저장/업데이트 시작 / Starting to save/update {len(keyword_frequency)} keywords to Notion")

    # 기존 키워드 조회
    existing_keywords = query_notion_database(KEYWORDS_DB_ID)
    existing_keyword_map = {}

    for record in existing_keywords:
        props = record.get("properties", {})
        keyword_prop = props.get("버츄얼 키워드", {}).get("title", [])
        if keyword_prop:
            keyword = keyword_prop[0].get("text", {}).get("content", "")
            existing_keyword_map[keyword] = record.get("id")

    logger.info(f"기존 키워드 수 / Existing keywords: {len(existing_keyword_map)}")

    # 키워드 저장 또는 업데이트
    updated_count = 0
    created_count = 0

    for keyword, frequency in sorted(keyword_frequency.items(), key=lambda x: x[1], reverse=True):
        if not keyword:
            continue

        category = categorize_keyword(keyword)
        related_streamers = keyword_to_streamer_count.get(keyword, 0)
        agency = keyword_to_agency.get(keyword, "기타")

        # 키워드 속성 생성
        properties = {
            "버츄얼 키워드": {
                "title": [
                    {
                        "text": {
                            "content": keyword
                        }
                    }
                ]
            },
            "언급 횟수": {
                "number": frequency
            },
            "카테고리": {
                "select": {
                    "name": category
                }
            },
            "트렌드": {
                "select": {
                    "name": "유지"  # 기본값
                }
            },
            "관련 스트리머 수": {
                "number": related_streamers
            }
        }

        # 카테고리(소속사) 정보 덮어쓰기 - 특정 소속사 정보가 있으면 업데이트
        if agency and agency != "기타":
            properties["카테고리"] = {
                "select": {
                    "name": agency
                }
            }

        # 기존 키워드 업데이트 또는 새로운 키워드 생성
        if keyword in existing_keyword_map:
            page_id = existing_keyword_map[keyword]
            if update_notion_page(page_id, properties):
                updated_count += 1
        else:
            if add_page_to_notion(KEYWORDS_DB_ID, properties):
                created_count += 1

    logger.info(f"생성된 키워드 / Created: {created_count}, 업데이트된 키워드 / Updated: {updated_count}")
    return created_count, updated_count


def export_dashboard_json(
    parsed_lives: List[Dict],
    keyword_frequency: Dict[str, int],
    keyword_to_streamer_count: Dict[str, int],
    keyword_to_agency: Dict[str, str]
) -> None:
    """
    대시보드용 JSON 데이터 파일 생성
    Export dashboard data as JSON file for the web frontend

    Args:
        parsed_lives: 파싱된 방송 데이터 / Parsed broadcast data
        keyword_frequency: 키워드 빈도 / Keyword frequency
        keyword_to_streamer_count: 키워드별 스트리머 수 / Streamer count per keyword
        keyword_to_agency: 키워드별 소속사 / Agency per keyword
    """
    # 소속사 이름 -> 영문 키 매핑
    agency_key_map = {
        "스텔라이브": "stellive",
        "이세계아이돌": "isekaiidol",
        "카론": "karon",
        "그림프로덕션": "grimpro",
        "AESTHER": "aesther",
        "개인세": "independent",
    }

    # 방송 데이터 변환
    streams = []
    for i, live in enumerate(parsed_lives):
        agency_kr = live.get("agency", "개인세")
        agency_key = agency_key_map.get(agency_kr, "independent")
        streams.append({
            "id": i + 1,
            "title": live.get("title", ""),
            "streamer": live.get("vtuber_name", ""),
            "viewers": live.get("concurrent_user_count", 0),
            "game": live.get("category_name", live.get("category", "")),
            "agency": agency_key,
            "channelId": live.get("channel_id", ""),
            "thumbnailUrl": live.get("thumbnail_url", ""),
            "liveUrl": live.get("live_url", ""),
        })

    # 키워드 데이터 변환 (상위 20개)
    sorted_keywords = sorted(keyword_frequency.items(), key=lambda x: x[1], reverse=True)[:20]
    keywords = []
    for i, (keyword, freq) in enumerate(sorted_keywords):
        if not keyword:
            continue
        agency = keyword_to_agency.get(keyword, "기타")
        agency_key = agency_key_map.get(agency, "independent")
        keywords.append({
            "id": i + 1,
            "name": keyword,
            "mentions": freq,
            "trend": "유지",
            "agency": agency_key,
            "relatedStreamers": keyword_to_streamer_count.get(keyword, 0),
        })

    # JSON 구조
    dashboard_data = {
        "lastUpdated": datetime.now().isoformat(),
        "streams": streams,
        "keywords": keywords,
        "stats": {
            "totalStreams": len(streams),
            "totalViewers": sum(s["viewers"] for s in streams),
            "totalKeywords": len(keywords),
        }
    }

    # 파일 저장
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dashboard_data, f, ensure_ascii=False, indent=2)

    logger.info(f"대시보드 JSON 내보내기 완료 / Dashboard JSON exported to: {output_path}")
    logger.info(f"  방송 {len(streams)}건, 키워드 {len(keywords)}건")


# ============================================================================
# 메인 함수 / Main Function
# ============================================================================

def main(dry_run: bool = False):
    """
    메인 실행 함수 - 전체 VTuber 수집 프로세스 실행
    Main execution function - runs the entire VTuber collection process

    Args:
        dry_run: Dry run 모드 여부 / Whether to run in dry-run mode
    """
    global DRY_RUN
    DRY_RUN = dry_run

    logger.info("=" * 80)
    logger.info("Chzzk VTuber 트렌드 수집기 시작 / Chzzk VTuber Trend Collector Started")
    if dry_run:
        logger.info("[DRY RUN MODE] 실제 데이터를 저장하지 않습니다 / [DRY RUN MODE] No data will be saved")
    logger.info("=" * 80)

    try:
        # 환경 변수 확인
        if not NOTION_API_KEY:
            raise ValueError("NOTION_API_KEY 환경 변수가 설정되지 않았습니다 / NOTION_API_KEY environment variable not set")

        # 1단계: 모든 VTuber의 라이브 스트림 검색
        logger.info("=" * 80)
        logger.info("1단계: 모든 VTuber의 라이브 스트림 검색 중 / Step 1: Searching for all VTuber live streams")
        logger.info("=" * 80)
        lives = fetch_all_vtuber_lives()

        if not lives:
            logger.warning("라이브 방송이 없습니다 / No live broadcasts found")
            return

        logger.info(f"총 {len(lives)}개의 라이브 발견 / Total {len(lives)} live broadcasts found")

        # 2단계: 라이브 데이터 파싱
        logger.info("=" * 80)
        logger.info("2단계: 라이브 데이터 파싱 중 / Step 2: Parsing live stream data")
        logger.info("=" * 80)
        parsed_lives = [parse_live_data(live) for live in lives]
        logger.info(f"파싱 완료 / Parsing completed")

        # 3단계: 키워드 추출 및 빈도 계산
        logger.info("=" * 80)
        logger.info("3단계: 키워드 추출 중 / Step 3: Extracting keywords from titles")
        logger.info("=" * 80)
        keyword_frequency, keyword_to_streamer_count, keyword_to_agency = process_keywords(lives)

        # 4단계: 방송 정보를 Notion에 저장
        logger.info("=" * 80)
        logger.info("4단계: 방송 정보를 Notion에 저장 중 / Step 4: Saving broadcasts to Notion")
        logger.info("=" * 80)
        broadcasts_saved = save_broadcasts_to_notion(parsed_lives)

        # 5단계: 키워드를 Notion에 저장 또는 업데이트
        logger.info("=" * 80)
        logger.info("5단계: 키워드를 Notion에 저장/업데이트 중 / Step 5: Saving/updating keywords in Notion")
        logger.info("=" * 80)
        keywords_created, keywords_updated = save_keywords_to_notion(
            keyword_frequency,
            keyword_to_streamer_count,
            keyword_to_agency
        )

        # 6단계: 대시보드용 JSON 데이터 내보내기
        logger.info("=" * 80)
        logger.info("6단계: 대시보드용 JSON 내보내기 / Step 6: Exporting JSON for dashboard")
        logger.info("=" * 80)
        export_dashboard_json(parsed_lives, keyword_frequency, keyword_to_streamer_count, keyword_to_agency)

        # 완료 로그
        logger.info("=" * 80)
        logger.info("Chzzk VTuber 트렌드 수집기 완료 / Chzzk VTuber Trend Collector Completed")
        logger.info("=" * 80)
        logger.info(f"수집된 라이브: {len(lives)}")
        logger.info(f"저장된 방송: {broadcasts_saved}")
        logger.info(f"생성된 키워드: {keywords_created}")
        logger.info(f"업데이트된 키워드: {keywords_updated}")
        logger.info(f"고유 키워드: {len(keyword_frequency)}")
        logger.info(f"실행 시간: {datetime.now()}")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"오류 발생 / Error occurred: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    # 인자 파싱
    parser = argparse.ArgumentParser(description="Chzzk VTuber 트렌드 수집기 / Chzzk VTuber Trend Collector")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="실제 데이터를 저장하지 않고 테스트만 수행 / Test without saving actual data"
    )

    args = parser.parse_args()

    # .env 파일 로드
    load_dotenv()

    # 메인 실행
    main(dry_run=args.dry_run)
