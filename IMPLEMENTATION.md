# 구현 상세 설명서 (Implementation Details)

## 프로젝트 구조 (Project Structure)

```
chzzk-trend/
├── collector.py           # 메인 수집 스크립트 (Main collection script)
├── config.py             # 설정 관리 (Configuration management)
├── requirements.txt      # Python 패키지 의존성 (Dependencies)
├── .env.example         # 환경 변수 템플릿 (Environment template)
├── .gitignore           # Git 무시 목록 (Git ignore list)
├── README.md            # 상세 설명서 (Detailed documentation)
├── QUICKSTART.md        # 빠른 시작 가이드 (Quick start guide)
└── IMPLEMENTATION.md    # 이 파일 (This file)
```

## 핵심 기능 (Core Features)

### 1. Chzzk API 연동 (Chzzk API Integration)

**파일**: `collector.py` - `fetch_chzzk_streams()` 함수

```python
def fetch_chzzk_streams() -> List[Dict]:
    """Chzzk에서 인기 라이브 스트림 데이터 가져오기"""
```

**주요 기능**:
- 두 가지 API 엔드포인트 시도 (fallback 메커니즘)
- 자동 재시도 로직
- JSON 응답 구조 자동 감지 (v1/v3 API 대응)
- 상세한 에러 로깅

**API 엔드포인트**:
1. `v1 API`: `/service/v1/search/lives?keyword=&offset=0&size=50`
2. `v3 API`: `/service/v3/lives?sortType=POPULAR&concurrentUserCount=0&size=50`

**응답 구조 처리**:
```
v1 API:     {content: [{liveTitle, liveImageUrl, ...}]}
v3 API:     {lives: [{title, thumbnailUrl, ...}]}
```

### 2. 키워드 추출 (Keyword Extraction)

**파일**: `collector.py` - `extract_keywords_from_title()` 함수

**처리 프로세스**:
```
제목 문자열
  ↓
공백 기준 분할 (Split by space)
  ↓
불용어 필터링 (Stopword filtering)
  ↓
길이 검증 (Length validation: 2글자 이상)
  ↓
특수문자만 제거 (Remove pure special chars)
  ↓
최종 키워드 리스트
```

**예시**:
```
입력: "롤 시즌2 랭크 올려드립니다 감자나 가즈아"
처리:
- 분할: ["롤", "시즌2", "랭크", "올려드립니다", "감자나", "가즈아"]
- 불용어 필터링: "올려드립니다" 제거 (불용어)
- 길이 필터: 모두 2글자 이상
- 결과: ["롤", "시즌2", "랭크", "감자나", "가즈아"]
```

### 3. 키워드 분류 (Keyword Categorization)

**파일**: `collector.py` - `categorize_keyword()` 함수

**분류 규칙**:

| 카테고리 | 판정 기준 | 예시 |
|---------|---------|------|
| 게임 | GAME_KEYWORDS 목록에 포함 | 롤, 발로란트, 스타크래프트 |
| 이슈 | ISSUE_KEYWORDS 목록에 포함 | 정치, 뉴스, 트렌드 |
| 인물 | 4글자 이하 + 알파벳 포함 | 박진영, 카이, 루시 |
| 기타 | 위 범주에 미포함 | 기타 모든 키워드 |

**구현 예**:
```python
def categorize_keyword(keyword: str) -> str:
    keyword_lower = keyword.lower()
    
    # 게임 키워드 확인
    if keyword_lower in GAME_KEYWORDS or \
       any(game in keyword_lower for game in ["롤", "발로", "스타"]):
        return "게임"
    
    # 이슈 키워드 확인
    if keyword_lower in ISSUE_KEYWORDS or \
       any(issue in keyword_lower for issue in ["정치", "뉴스"]):
        return "이슈"
    
    # 인물 확인
    if len(keyword) <= 4 and any(c.isalpha() for c in keyword):
        return "인물"
    
    return "기타"
```

### 4. Notion API 연동 (Notion API Integration)

**파일**: `collector.py` - 여러 Notion 함수들

#### 4-1. 데이터베이스 쿼리 (Query Database)
```python
def query_notion_database(database_id: str) -> List[Dict]:
```
- POST 요청: `/databases/{id}/query`
- 용도: 기존 데이터 조회 (중복 방지)
- 반환: 데이터베이스 페이지 목록

#### 4-2. 새 페이지 추가 (Create Page)
```python
def add_page_to_notion(database_id: str, properties: Dict) -> bool:
```
- POST 요청: `/pages`
- 용도: 새로운 키워드/방송 정보 추가
- 페이로드 구조:
```json
{
  "parent": {"database_id": "db_id"},
  "properties": {
    "Title": {"title": [{"text": {"content": "..."}}]},
    "Number": {"number": 123},
    "Select": {"select": {"name": "option"}},
    "URL": {"url": "https://..."}
  }
}
```

#### 4-3. 페이지 업데이트 (Update Page)
```python
def update_notion_page(page_id: str, properties: Dict) -> bool:
```
- PATCH 요청: `/pages/{id}`
- 용도: 기존 키워드 정보 업데이트
- 사용 예: 언급 횟수 증가

### 5. 한국어 불용어 처리 (Korean Stopword Filtering)

**파일**: `collector.py` 및 `config.py`

**불용어 목록** (약 150개):
- 조사: 은, 는, 이, 가, 을, 를, 의, 에, 등
- 동사: 하다, 되다, 있다, 등
- 대명사: 나, 너, 우리, 그, 저, 등
- 기타: 것, 수, 때, 중, 등

**성능**: O(1) 해시셋 조회로 빠른 필터링

### 6. 에러 처리 및 로깅 (Error Handling & Logging)

**파일**: `collector.py` - 모든 함수

**로그 레벨**:
- INFO: 정상 작동 정보
- WARNING: 부분 실패 (일부 API 실패 등)
- ERROR: 주요 기능 실패

**에러 시나리오**:
```
1. Chzzk API 실패
   → 다음 엔드포인트 시도
   → 모두 실패하면 경고 로깅 후 계속

2. Notion API 실패
   → 해당 항목 스킵
   → 에러 메시지 로깅
   → 다음 항목 계속 처리

3. JSON 파싱 오류
   → 해당 스트림 스킵
   → 경고 로깅
   → 다음 스트림 계속 처리
```

## 데이터 흐름 (Data Flow)

```
┌─────────────────────┐
│  Chzzk API Server   │
└──────────┬──────────┘
           │ JSON
           ▼
    ┌─────────────────┐
    │ fetch_streams() │
    └────────┬────────┘
             │
             ▼
    ┌──────────────────────┐
    │ parse_stream_data()  │ ← JSON → Python Dict
    └────────┬─────────────┘
             │
             ▼
    ┌──────────────────────────────┐
    │ extract_keywords_from_title()│ ← 제목 → 키워드 리스트
    └────────┬─────────────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ categorize_keyword()   │ ← 키워드 → 카테고리
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────────────────┐
    │ save_keywords_to_notion()          │
    │ save_broadcasts_to_notion()        │
    └────────┬───────────────────────────┘
             │ HTTP (Bearer Token)
             ▼
    ┌──────────────────┐
    │ Notion API       │
    │ (v1/databases)   │
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │ Notion Database  │
    │ (Keywords, etc)  │
    └──────────────────┘
```

## 설정 관리 (Configuration Management)

**파일**: `config.py`

**설정 구조**:
```python
# Notion 설정
NOTION_API_KEY = "..."
KEYWORDS_DB_ID = "..."
BROADCASTS_DB_ID = "..."

# Chzzk 설정
CHZZK_API_ENDPOINTS = [...]
HTTP_TIMEOUT = 10

# 로깅 설정
LOG_FILE_PATH = "chzzk_collector.log"
LOG_LEVEL = "INFO"

# 키워드 처리
MIN_KEYWORD_LENGTH = 2
MIN_KEYWORD_FREQUENCY = 1

# 한국어
KOREAN_STOPWORDS = {...}
GAME_KEYWORDS = {...}
ISSUE_KEYWORDS = {...}
```

**용도**: 중앙 집중식 설정 관리 → 여러 스크립트 간 공유

## 성능 고려사항 (Performance)

### API 호출 최적화
- 데이터베이스 쿼리: 페이지네이션 지원
- 중복 체크: O(1) 해시셋 조회
- 배치 처리: 여러 항목 한 번에 처리

### 메모리 사용
- 스트림 처리: 메모리에 전체 로드 (50개 기준 약 1-2MB)
- 키워드 저장: 딕셔너리 및 해시셋 (효율적)

### 시간 복잡도
- 키워드 추출: O(n) (n = 단어 개수)
- 불용어 필터링: O(1) per word
- 키워드 분류: O(1) 해시 조회
- 전체 실행 시간: ~5-10초 (네트워크 포함)

## 보안 고려사항 (Security)

### API 키 관리
```python
# ✓ 올바른 방법
NOTION_API_KEY = os.getenv("NOTION_API_KEY")  # 환경 변수

# ✗ 잘못된 방법
NOTION_API_KEY = "sk-..."  # 하드코딩 금지
```

### .env 파일 관리
```bash
# .gitignore에 포함
.env

# 배포 시 환경 변수로 설정
export NOTION_API_KEY=...
```

### HTTPS 사용
```python
# Notion API는 항상 HTTPS 사용
NOTION_API_URL = "https://api.notion.com/v1"

# HTTP는 자동으로 HTTPS로 업그레이드
response = requests.get("http://...", ...)  # → https://...
```

## 테스트 (Testing)

### 문법 검증
```bash
python -m py_compile collector.py
```

### 환경 검증
```bash
python -c "from config import validate_config; validate_config()"
```

### 실행 테스트 (제한된 환경)
```bash
# 안전 모드 (dry-run)
SAFE_MODE=true python collector.py
```

## 확장성 (Extensibility)

### 새로운 데이터 소스 추가
```python
# 새로운 API 엔드포인트 추가
CHZZK_API_ENDPOINTS.append("https://new-api-endpoint.com/...")

# 또는 config.py에서 관리
```

### 키워드 분류 규칙 개선
```python
# config.py에서 키워드 목록 수정
GAME_KEYWORDS.add("새로운 게임명")

# 또는 categorize_keyword() 함수 개선
```

### 데이터베이스 스키마 확장
```python
# collector.py에서 properties 추가
properties = {
    "기존 필드": {...},
    "새로운 필드": {
        "rich_text": [{"text": {"content": "..."}}]
    }
}
```

## 문제 해결 가이드 (Troubleshooting Guide)

### 로그 분석
```bash
# 에러 메시지만 조회
grep ERROR chzzk_collector.log

# 특정 시간대 로그 조회
grep "2026-04-09 20:" chzzk_collector.log

# API 호출 추적
grep "API" chzzk_collector.log
```

### 디버깅
```python
# collector.py 수정: DEBUG 모드 추가
import logging
logging.basicConfig(level=logging.DEBUG)

# 또는
logger.setLevel(logging.DEBUG)
```

### API 응답 확인
```python
# collector.py 수정: 응답 로깅 추가
logger.debug(f"API Response: {json.dumps(data, ensure_ascii=False)}")
```

## 유지보수 (Maintenance)

### 정기 점검 항목
- [ ] 로그 파일 크기 확인 (정리 필요시)
- [ ] Notion API 변경사항 확인
- [ ] Chzzk API 변경사항 확인
- [ ] Python 패키지 업데이트 확인

### 백업
```bash
# 중요한 파일 백업
cp collector.py collector.py.bak
cp config.py config.py.bak
```

## 참고 자료 (References)

- [Notion API Docs](https://developers.notion.com/)
- [Requests Library](https://requests.readthedocs.io/)
- [Python Logging](https://docs.python.org/3/library/logging.html)
- [Korean NLP](https://github.com/konlpy/konlpy)
