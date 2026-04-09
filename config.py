"""
설정 파일 / Configuration file
Chzzk VTuber 트렌드 수집기의 모든 설정을 한 곳에서 관리합니다.
Manages all configuration for Chzzk VTuber trend collector
"""

import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# ============================================================================
# Notion API 설정 / Notion API Configuration
# ============================================================================

# Notion API 키 (환경 변수에서 로드)
NOTION_API_KEY = os.getenv("NOTION_API_KEY")

# Notion 데이터베이스 ID (치지직 버츄얼 트렌드 및 방송 데이터베이스)
KEYWORDS_DB_ID = "a7e10f4bd05c4ef2962f73bdefa2b330"  # 치지직 버츄얼 트렌드
BROADCASTS_DB_ID = "dcf381e084e44b128a3731948ce92d5d"  # 치지직 버츄얼 방송

# Notion API 기본 URL
NOTION_API_URL = "https://api.notion.com/v1"

# Notion API 버전
NOTION_API_VERSION = "2022-06-28"

# ============================================================================
# VTuber 데이터베이스 / VTuber Database
# ============================================================================

# VTuber 채널 ID 기반 데이터베이스 / VTuber Channel ID based database
# 채널 ID로 직접 라이브 상태를 조회하는 방식 (검색보다 정확함)
# Format: { "이름": {"agency": "소속사", "channel_id": "치지직 채널 ID"} }
VTUBER_DATABASE = {
    # 스텔라이브 1기 미스틱 / Stellive Gen 1 Mystic
    "아야츠노 유니": {
        "agency": "스텔라이브",
        "channel_id": None,  # TODO: 채널 ID 확인 필요
    },

    # 스텔라이브 2기 유니버스 / Stellive Gen 2 Universe
    "시라유키 히나": {
        "agency": "스텔라이브",
        "channel_id": None,  # TODO: 채널 ID 확인 필요
    },
    "네네코 마시로": {
        "agency": "스텔라이브",
        "channel_id": "4515b179f86b67b4981e16190817c580",
    },
    "아카네 리제": {
        "agency": "스텔라이브",
        "channel_id": "4325b1d5bbc321fad3042306646e2e50",
    },
    "아라하시 타비": {
        "agency": "스텔라이브",
        "channel_id": "a6c4ddb09cdb160478996007bff35296",
    },

    # 스텔라이브 3기 클리셰 / Stellive Gen 3 Cliche
    "텐코 시부키": {
        "agency": "스텔라이브",
        "channel_id": "64d76089fba26b180d9c9e48a32600d9",
    },
    "아오쿠모 린": {
        "agency": "스텔라이브",
        "channel_id": "516937b5f85cbf2249ce31b0ad046b0f",
    },
    "하나코 나나": {
        "agency": "스텔라이브",
        "channel_id": "4d812b586ff63f8a2946e64fa860bbf5",
    },
    "유즈하 리코": {
        "agency": "스텔라이브",
        "channel_id": "8fd39bb8de623317de90654718638b10",
    },

    # ※ 이세계아이돌은 치지직이 아닌 SOOP 플랫폼에서 활동합니다
    # ※ ISEGYE IDOL streams on SOOP, not CHZZK

    # 카론, 그림프로덕션, AESTHER 등 추가 예정
    # Note: 카론, 그림프로덕션, AESTHER members can be added later
    # 채널 ID는 치지직 채널 URL에서 확인 가능:
    # https://chzzk.naver.com/{channelId}
}

# ============================================================================
# Chzzk API 설정 / Chzzk API Configuration
# ============================================================================

# Chzzk API 엔드포인트
CHZZK_SEARCH_CHANNELS_API = "https://api.chzzk.naver.com/service/v1/search/channels"
CHZZK_LIVE_DETAIL_API = "https://api.chzzk.naver.com/service/v3/channels/{channelId}/live-detail"
CHZZK_SEARCH_LIVES_API = "https://api.chzzk.naver.com/service/v1/search/lives"

# HTTP 요청 타임아웃 (초 / seconds)
HTTP_TIMEOUT = 10

# HTTP 요청 재시도 횟수
HTTP_RETRY_COUNT = 3

# ============================================================================
# 로깅 설정 / Logging Configuration
# ============================================================================

# 로그 파일 경로
LOG_FILE_PATH = "chzzk_collector.log"

# 로그 레벨
LOG_LEVEL = "INFO"

# 로그 형식
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ============================================================================
# 키워드 처리 설정 / Keyword Processing Configuration
# ============================================================================

# 최소 키워드 길이 (글자 / characters)
MIN_KEYWORD_LENGTH = 2

# 최대 키워드 길이 (글자 / characters)
MAX_KEYWORD_LENGTH = 50

# 최소 단어 빈도 (필터링하지 않으려면 0 또는 1로 설정)
MIN_KEYWORD_FREQUENCY = 1

# 추출할 상위 키워드 개수 (0은 모두 추출)
TOP_KEYWORDS_LIMIT = 0

# ============================================================================
# 한국어 불용어 설정 / Korean Stopwords Configuration
# ============================================================================

# 불용어 목록
KOREAN_STOPWORDS = {
    # 조사 / Particles
    "은", "는", "이", "가", "을", "를", "의", "에", "에서", "로", "으로",
    "와", "과", "도", "들", "이다", "있다", "하다", "되다", "되었다", "입니다",
    "있습니다", "합니다", "아요", "어요", "해요", "네요", "군요", "었어요",

    # 동사 / Verbs
    "한다", "된다", "왔다", "갔다", "나오", "들어", "나가", "올라", "내려",

    # 명사 / Nouns
    "수", "것", "들", "때", "중", "후", "전", "위", "아래", "옆", "안", "밖",
    "여기", "저기", "거기", "어디", "누가", "뭐", "뭔가", "뭐하", "너", "나",
    "우리", "저희", "그", "저", "그런", "이런", "저런", "어떤", "어떻게",
    "왜", "언제", "몇", "약", "정도", "혹은", "또는", "그리고", "그래서",
    "만약", "만", "비롯", "통해", "때문에", "경우", "그러나", "그런데",

    # 감탄사 / Interjections
    "아", "어", "오", "음", "어머", "어라", "응", "네", "아니", "괜찮",
    "별로", "정말", "너무", "아주", "매우", "정도", "충분", "상당", "상당히",
    "꽤", "제법", "웬지", "자꾸만", "항상", "늘", "자주", "가끔", "드물",
    "한번", "몇번", "여러번", "많", "많이", "적", "적게", "약", "거의", "꼭",
    "다", "모두", "모", "어", "라", "지", "까", "나", "요", "어서", "군", "단",

    # 이모티콘/반복 / Emoticons/Repetitions
    "ㅋ", "ㅋㅋ", "ㅋㅋㅋ", "ㅠ", "ㅜ", "웃음",

    # 기타 / Others
    "실시간", "현재", "지금", "방금", "아까", "어제", "내일", "모레",
    "오늘", "이번", "지난", "다음", "이전", "새", "낡", "오래", "최근",
    "최신", "최", "최고", "최악", "최대", "최소", "첫", "마지막", "끝",

    # VTuber 관련 불용어 / VTuber-related stopwords
    "라이브", "방송", "스트리밍", "스트림", "생방", "방금", "지금", "오늘",
    "버츄얼", "버추얼", "튜버", "버튜버"
}

# ============================================================================
# 게임/콘텐츠 키워드 / Game/Content Keywords
# ============================================================================

GAME_KEYWORDS = {
    # 인기 게임 / Popular games
    "발로란트", "롤", "롤전", "롤드컵", "리그오브레전드", "스타", "스타크래프트",
    "디아블로", "오버워치", "오버워치2", "팬텀포스", "던파", "던전앤파이터",
    "로스트아크", "로아", "메이플", "메이플스토리", "사이퍼즈", "배틀그라운드",
    "배그", "바람의나라", "검은사막", "오딘", "아이온", "블레이드", "신라",
    "제2의나라", "풍연", "피파", "마향", "타이니", "이터널", "이터널시티",

    # 게임 관련 용어 / Gaming terms
    "게임", "게임하", "게이밍", "플레이", "스트림", "라이브", "생방", "방송",
    "게임스트리밍", "게임방송", "플레이스테이션", "ps5", "엑스박스", "닌텐도",
    "pc방", "pc게임", "모바일게임", "모게", "콘솔", "게임기"
}

# ============================================================================
# VTuber 활동 카테고리 / VTuber Activity Categories
# ============================================================================

VTUBER_ACTIVITY_KEYWORDS = {
    # 음악 활동 / Music activities
    "노래", "노래방", "가창", "커버곡", "음악", "콘서트", "라이브공연",
    "싱싱", "가라오케", "뮤직",

    # 게임 / Gaming
    "게임", "플레이", "발로란트", "롤", "마리오",

    # 채팅/잡담 / Talking/Chat
    "잡담", "잡담방송", "채팅", "수다", "대화", "잡담", "잔잔",

    # 일상 활동 / Daily activities
    "식사", "요리", "밥", "점심", "저녁", "아침",

    # 인터랙션 / Interaction
    "반응영상", "댓글", "시청자", "팬미팅", "팬", "스페셜",
    "콜라보", "협력", "함께", "같이"
}

# ============================================================================
# 이슈 키워드 / Issue Keywords
# ============================================================================

ISSUE_KEYWORDS = {
    # 정치/사회 / Politics/Society
    "정치", "선거", "투표", "국회", "의원", "법안", "시위", "시사",

    # 뉴스/이슈 / News/Issues
    "뉴스", "속보", "중단", "공지", "핫이슈", "이슈", "사건", "사고",

    # 트렌드 / Trends
    "트렌드", "핫", "랭킹", "차트", "순위", "일일", "주간", "월간",
    "연간", "베스트", "탑", "톱", "랭킹", "인기", "인기도", "조회",

    # 연예/인물 / Entertainment/People
    "조회수", "재생", "구독", "팔로", "팬", "팬덤", "셀러브리티", "연예",
    "연예인", "유명", "유명인", "스타", "스타덤", "인기도", "루머", "설",

    # 평가 / Reviews/Opinions
    "의혹", "논란", "비판", "비난", "옹호", "지지", "반대", "좋아",
    "싫어", "대박", "꿀잼", "좋음", "별로", "최악", "끔찍", "충격",
    "깜짝", "놀라", "경악", "분노", "화남", "슬픔", "감동", "감정"
}

# ============================================================================
# 데이터 처리 설정 / Data Processing Configuration
# ============================================================================

# 중복 제거 시 비교 기준 (대소문자 구분 여부)
CASE_SENSITIVE = False

# 최신 데이터만 저장 (지정된 시간 이내)
KEEP_RECENT_ONLY = False
RECENT_DATA_HOURS = 24

# ============================================================================
# 배포 환경 설정 / Deployment Configuration
# ============================================================================

# 환경 (development, staging, production)
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# 디버그 모드
DEBUG = ENVIRONMENT == "development"

# 안전 모드 (실제 저장하지 않고 테스트만 하기)
SAFE_MODE = os.getenv("SAFE_MODE", "false").lower() == "true"

# ============================================================================
# 설정 유효성 검사 / Configuration Validation
# ============================================================================

def validate_config():
    """설정 유효성 검사 / Validate configuration"""
    errors = []

    if not NOTION_API_KEY:
        errors.append("NOTION_API_KEY is not set. Please set it in .env file.")

    if not KEYWORDS_DB_ID:
        errors.append("KEYWORDS_DB_ID is not set.")

    if not BROADCASTS_DB_ID:
        errors.append("BROADCASTS_DB_ID is not set.")

    if not VTUBER_DATABASE:
        errors.append("VTUBER_DATABASE is empty.")

    if errors:
        raise ValueError("\n".join(errors))

    return True


if __name__ == "__main__":
    # 설정 검증
    try:
        validate_config()
        print("모든 설정이 유효합니다. / All configurations are valid.")
        print(f"VTuber 데이터베이스 크기 / VTuber database size: {len(VTUBER_DATABASE)}")
        print(f"대체 이름 매핑 크기 / Alternate name mappings: {len(VTUBER_ALTERNATE_NAMES)}")
    except ValueError as e:
        print(f"설정 오류 / Configuration error:\n{e}")
