# 빠른 시작 가이드 (Quick Start Guide)

## 5분 안에 시작하기 / Get Started in 5 Minutes

### 1단계: 필수 패키지 설치 (Step 1: Install Dependencies)
```bash
pip install -r requirements.txt
```

### 2단계: Notion API 키 설정 (Step 2: Set Up Notion API Key)

#### 2-1. Notion Integration 생성
1. 웹 브라우저에서 https://www.notion.so/my-integrations 접속
2. "Create new integration" 버튼 클릭
3. 이름 입력: `Chzzk Trend Collector`
4. 생성 후 "Integration Token" 복사

#### 2-2. .env 파일 생성
```bash
cp .env.example .env
```

#### 2-3. 텍스트 에디터로 .env 파일 열기
```bash
# Windows
notepad .env

# macOS
open .env

# Linux
nano .env
```

복사한 토큰을 붙여넣기:
```
NOTION_API_KEY=your_token_here
```

#### 2-4. Notion 데이터베이스에 인테그레이션 권한 추가
1. Notion에서 "Chzzk 트렌드" 페이지 열기
2. 각 데이터베이스(Keywords, Broadcasts)마다:
   - 우상단 "Share" 버튼 클릭
   - "+ Add guests" → 생성한 Integration 선택
   - "Edit" 이상의 권한 선택

### 3단계: 스크립트 실행 (Step 3: Run the Script)
```bash
python collector.py
```

### 예상 출력 (Expected Output)
```
================================================================================
Chzzk 트렌드 수집기 시작 / Chzzk Trend Collector Started
================================================================================
2026-04-09 20:30:45,123 - __main__ - INFO - 1단계: Chzzk에서 스트림 데이터 가져오는 중
...
2026-04-09 20:30:52,456 - __main__ - INFO - 5단계: 키워드를 Notion에 저장/업데이트 중
...
================================================================================
Chzzk 트렌드 수집기 완료 / Chzzk Trend Collector Completed
================================================================================
```

## 문제 해결 (Troubleshooting)

### 문제 1: "ModuleNotFoundError: No module named 'requests'"
**해결책**: 패키지 설치 확인
```bash
pip install -r requirements.txt
```

### 문제 2: "NOTION_API_KEY 환경 변수가 설정되지 않았습니다"
**해결책**: .env 파일 확인
```bash
# .env 파일이 있는지 확인
ls -la .env

# API 키가 제대로 설정되었는지 확인
cat .env
```

### 문제 3: "Notion 페이지 생성 실패" 또는 "Invalid request body"
**해결책**: 데이터베이스 ID 확인
1. Notion 데이터베이스 URL 확인
2. collector.py 파일에서 다음 부분 수정:
   ```python
   KEYWORDS_DB_ID = "your_database_id"
   BROADCASTS_DB_ID = "your_database_id"
   ```
   데이터베이스 ID는 URL에서 확인 가능:
   ```
   https://www.notion.so/workspace/{DATABASE_ID}?v=...
   ```

### 문제 4: Chzzk API에서 데이터를 가져올 수 없음
**해결책**: 네트워크 확인
```bash
# 인터넷 연결 확인
ping api.chzzk.naver.com

# 로그 파일 확인
tail -f chzzk_collector.log
```

## 다음 단계 (Next Steps)

1. **정기적 실행 설정** - 매일 자동으로 실행하도록 설정
2. **로그 모니터링** - `chzzk_collector.log` 파일 확인
3. **Notion 대시보드** - 수집된 데이터 분석 및 시각화
4. **커스터마이징** - 키워드 분류 규칙 수정

## 유용한 명령어 (Useful Commands)

```bash
# 스크립트 실행 (자세한 로그 출력)
python collector.py

# 로그 파일 실시간 확인
tail -f chzzk_collector.log

# 최근 100줄 로그 확인
tail -100 chzzk_collector.log

# 환경 변수 확인
grep NOTION_API_KEY .env

# 설정 검증
python -c "from config import validate_config; validate_config()"
```

## 일정 기반 실행 (Scheduled Execution)

### Linux/macOS - Cron
```bash
# crontab 편집
crontab -e

# 매일 10:00 AM 실행
0 10 * * * cd /path/to/chzzk-trend && python collector.py >> chzzk_collector.log 2>&1
```

### Windows - Task Scheduler
1. "Task Scheduler" 열기
2. "Create Basic Task" 클릭
3. 이름: `Chzzk Trend Collector`
4. 트리거: Daily, 10:00 AM
5. 작업: 프로그램 시작
   - 프로그램: `python.exe`
   - 인수: `collector.py`
   - 시작 위치: `/path/to/chzzk-trend`

## 추가 도움말 (Additional Help)

- README.md - 상세 설명서
- config.py - 모든 설정 옵션
- collector.py - 소스 코드 (한국어 주석 포함)

문제가 있으시면:
1. chzzk_collector.log 파일 확인
2. README.md의 Troubleshooting 섹션 참고
3. 소스 코드의 주석 확인
