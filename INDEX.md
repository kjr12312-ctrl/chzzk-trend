# Chzzk 트렌드 수집기 - 파일 인덱스

모든 파일을 용도별로 정렬했습니다. 필요한 파일부터 읽으세요!

---

## 1. 지금 바로 시작하기 (Start Now)

**대상**: 빠르게 설정하고 실행하고 싶은 사람

1. [QUICKSTART.md](QUICKSTART.md) - 5분 안에 시작하기
   - 패키지 설치
   - Notion API 키 설정
   - 첫 실행

---

## 2. 상세한 설명서 (Learn Everything)

**대상**: 모든 기능을 이해하고 싶은 사람

1. [README.md](README.md) - 완전한 설명서
   - 기능 소개
   - 설치 방법
   - 사용 방법
   - 데이터베이스 스키마
   - 트러블슈팅
   - FAQ

2. [IMPLEMENTATION.md](IMPLEMENTATION.md) - 구현 상세 설명
   - 프로젝트 구조
   - 핵심 기능 설명
   - 데이터 흐름
   - 성능 최적화
   - 보안
   - 확장성

---

## 3. 필수 코드 파일 (Core Code)

### [collector.py](collector.py) (659줄, 25KB)
**메인 스크립트 - 이것이 전부입니다!**

주요 함수:
- `fetch_chzzk_streams()` - Chzzk에서 데이터 가져오기
- `extract_keywords_from_title()` - 키워드 추출
- `categorize_keyword()` - 키워드 분류
- `save_keywords_to_notion()` - Notion에 저장
- `main()` - 전체 실행

특징:
- 한국어 주석 포함
- 에러 처리 완비
- 상세한 로깅

사용:
```bash
python collector.py
```

### [config.py](config.py) (210줄, 8.3KB)
**모든 설정 한 곳에서 관리**

포함:
- Notion API 설정
- Chzzk API 엔드포인트
- 한국어 불용어 (약 150개)
- 게임 키워드 목록
- 이슈 키워드 목록

용도: 여러 스크립트에서 공유할 수 있는 중앙 설정

---

## 4. 설정 파일 (Configuration)

### [.env.example](.env.example)
**환경 변수 템플릿**

사용:
```bash
cp .env.example .env
# .env 파일 수정: NOTION_API_KEY 입력
```

### [requirements.txt](requirements.txt)
**Python 패키지 의존성**

설치:
```bash
pip install -r requirements.txt
```

포함: requests, python-dotenv

### [.gitignore](.gitignore)
**Git 제외 목록**

제외:
- .env (API 키 보호)
- *.log (로그 파일)
- __pycache__ (Python 캐시)

---

## 5. 참고 자료 (Reference)

### [STRUCTURE.txt](STRUCTURE.txt)
**파일 구조 및 내용 요약**

- 파일별 설명
- 주요 기능 목록
- 데이터베이스 스키마
- 기술 스택

### [INDEX.md](INDEX.md) (이 파일)
**모든 파일 가이드**

---

## 빠른 참조 (Quick Reference)

### 문서 읽는 순서

초보자:
```
QUICKSTART.md (5분)
  ↓
README.md (30분)
  ↓
collector.py (코드 리뷰)
```

개발자:
```
IMPLEMENTATION.md (이해)
  ↓
config.py (설정)
  ↓
collector.py (구현)
```

### 자주 하는 작업

**설정하기**
1. `cp .env.example .env`
2. `.env` 파일 편집
3. Notion 데이터베이스 권한 추가

**실행하기**
```bash
python collector.py
```

**로그 확인하기**
```bash
tail -f chzzk_collector.log
```

**문제 해결**
1. `chzzk_collector.log` 확인
2. README.md의 Troubleshooting 섹션 읽기
3. `config.py` 설정 확인

### 파일 크기 (크기 순)

1. collector.py (25KB) - 메인 스크립트
2. IMPLEMENTATION.md (11KB) - 상세 설명
3. STRUCTURE.txt (8.3KB) - 요약
4. config.py (8.3KB) - 설정
5. README.md (7.8KB) - 설명서
6. QUICKSTART.md (4.4KB) - 빠른 시작
7. .gitignore (352B)
8. .env.example (127B)
9. requirements.txt (38B)

### 환경 구성

```
언어: Python 3.7+
라이브러리:
  - requests (HTTP)
  - python-dotenv (환경 변수)

API:
  - Chzzk API (비공식, 데이터 수집)
  - Notion API (공식, 데이터 저장)

플랫폼: Windows / macOS / Linux
```

---

## 추가 정보

### 프로젝트 경로
```
/sessions/great-ecstatic-albattani/mnt/workspace-2022/chzzk-trend/
```

### Notion 데이터베이스

Keywords 데이터베이스:
- ID: `da54dd8b-086c-4f68-845f-5239759461cd`
- 키워드, 언급 횟수, 카테고리, 트렌드 등

Broadcasts 데이터베이스:
- ID: `32685647-5de6-4ae6-83b7-84bb328acc9f`
- 방송 제목, 스트리머, 채널ID, 시청자 수 등

### 기술 하이라이트

✓ 비동기 프로세싱 지원
✓ 자동 중복 제거
✓ 한국어 자연어 처리
✓ 자동 분류 및 카테고리
✓ 상세한 로깅
✓ 에러 복구
✓ 설정 중앙 관리
✓ 완전한 한국어 주석

---

## 다음 단계

1. QUICKSTART.md 읽기 (5분)
2. `.env` 파일 설정
3. `python collector.py` 실행
4. Notion에서 결과 확인
5. 필요시 config.py 커스터마이징
6. Cron으로 정기 실행 설정

---

**시작할 준비가 되셨나요?** [QUICKSTART.md](QUICKSTART.md)로 이동하세요!
