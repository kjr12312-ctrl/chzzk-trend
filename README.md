# Chzzk 트렌드 수집기 (Chzzk Trend Collector)

Chzzk (Naver의 라이브 스트리밍 플랫폼)에서 인기 있는 라이브 스트림 데이터를 수집하고, 스트림 제목에서 키워드를 추출하여 Notion 데이터베이스에 저장하는 Python 스크립트입니다.

## 기능 (Features)

- **Chzzk API 연동**: 비공식 Chzzk API를 사용하여 인기 라이브 스트림 데이터 수집
- **자동 키워드 추출**: 스트림 제목에서 의미 있는 키워드 자동 추출
- **한국어 자연어 처리**: 한국어 불용어 필터링 및 키워드 정제
- **자동 분류**: 추출된 키워드를 게임/이슈/인물/기타로 자동 분류
- **Notion 통합**: 수집된 데이터를 Notion 데이터베이스에 자동 저장/업데이트
- **중복 방지**: 기존 데이터와 비교하여 중복 저장 방지
- **상세한 로깅**: 실행 과정을 파일과 콘솔에 로깅

## 필수 요구사항 (Requirements)

- Python 3.7+
- Notion API 키
- 인터넷 연결

## 설치 (Installation)

### 1. 저장소 클론 또는 파일 다운로드
```bash
cd /path/to/chzzk-trend
```

### 2. Python 패키지 설치
```bash
pip install -r requirements.txt
```

### 3. Notion API 키 설정

#### 3-1. Notion Integration 생성
1. https://www.notion.so/my-integrations 에 접속
2. "새 인테그레이션 만들기" (Create new integration) 클릭
3. 이름 입력 (예: "Chzzk Trend Collector")
4. 생성된 API 키 복사

#### 3-2. Notion 데이터베이스에 인테그레이션 연결
1. Chzzk 트렌드 Notion 워크스페이스 열기
2. 각 데이터베이스 상단 우측의 공유 버튼 클릭
3. 생성한 인테그레이션 추가 (Edit/Full access 권한)

#### 3-3. .env 파일 생성
```bash
cp .env.example .env
```

.env 파일을 편집하여 NOTION_API_KEY 값 입력:
```
NOTION_API_KEY=your_notion_api_key_here
```

## 사용법 (Usage)

### 기본 실행
```bash
python collector.py
```

### 예약 실행 (Cron)
```bash
# 매일 오전 10시에 실행
0 10 * * * cd /path/to/chzzk-trend && python collector.py
```

### 로그 확인
```bash
tail -f chzzk_collector.log
```

## 데이터베이스 스키마 (Database Schema)

### 1. Keywords 데이터베이스
추출된 키워드와 관련 통계를 저장합니다.

| 속성 | 타입 | 설명 |
|------|------|------|
| 키워드 | Title | 추출된 키워드 |
| 언급 횟수 | Number | 스트림 제목에서 나타난 횟수 |
| 카테고리 | Select | 게임 / 이슈 / 인물 / 기타 |
| 관련 방송 수 | Number | 이 키워드가 포함된 방송 수 |
| 트렌드 | Select | 급상승 / 유지 / 하락 |

### 2. Broadcasts 데이터베이스
수집된 라이브 스트림 정보를 저장합니다.

| 속성 | 타입 | 설명 |
|------|------|------|
| 방송 제목 | Title | 스트림 제목 |
| 스트리머 | Text | 스트리머 이름 |
| 채널ID | Text | Chzzk 채널 ID |
| 시청자 수 | Number | 동시 시청자 수 |
| 카테고리 | Text | 방송 카테고리 |
| 썸네일 URL | URL | 썸네일 이미지 URL |
| 방송 URL | URL | 라이브 스트림 URL |
| 관련 키워드 | Multi-select | 추출된 키워드들 |

## 작동 원리 (How It Works)

### 1. 데이터 수집 (Data Collection)
```
Chzzk API → 인기 라이브 스트림 데이터 (Popular live stream data)
```

### 2. 키워드 추출 (Keyword Extraction)
```
스트림 제목 → 공백 기준 분할 → 불용어 필터링 → 키워드 리스트
(Stream title) → (Split by space) → (Filter stopwords) → (Keyword list)
```

### 3. 키워드 분류 (Keyword Categorization)
```
키워드 → 게임/이슈/인물 여부 확인 → 카테고리 할당 → 기타 분류
(Keyword) → (Check category) → (Assign category) → (Default: Others)
```

### 4. Notion 저장 (Save to Notion)
```
키워드/방송 정보 → 기존 데이터 중복 확인 → 신규 데이터 추가/기존 데이터 업데이트
(Keyword/Broadcast) → (Check duplicates) → (Add new/Update existing)
```

## 키워드 분류 규칙 (Keyword Categorization Rules)

### 게임 (Game)
- 롤, 발로란트, 스타크래프트, 던파, 로아 등 게임 관련 키워드
- 게임, 게이밍, 스트림, 플레이 등

### 이슈 (Issue)
- 정치, 선거, 뉴스, 트렌드 등 시사 관련 키워드
- 인기, 랭킹, 이슈, 논란 등

### 인물 (Person)
- 스트리머나 유명인의 이름으로 추정되는 짧은 단어

### 기타 (Other)
- 위의 카테고리에 해당하지 않는 모든 키워드

## 불용어 (Stopwords)

다음 한국어 단어들은 자동으로 제거됩니다:
- 조사: 은, 는, 이, 가, 을, 를, 의, 에, 등
- 동사: 이다, 있다, 하다, 되다, 등
- 대명사: 나, 너, 우리, 그, 저, 등
- 기타: 것, 것들, 수, 중, 후, 등

## 에러 처리 (Error Handling)

### Chzzk API 연결 실패
- 두 개의 엔드포인트 중 하나가 실패해도 다른 엔드포인트 시도
- API 응답 구조가 예상과 다르면 경고 로깅

### Notion API 연결 실패
- API 키 확인
- 데이터베이스 접근 권한 확인
- 네트워크 연결 확인

### 데이터 형식 오류
- JSON 파싱 실패 시 해당 항목 스킵
- 필드 누락 시 기본값 사용

## 로깅 (Logging)

로그는 다음 두 곳에 저장됩니다:

1. **파일 로깅**: `chzzk_collector.log`
   - 모든 실행 기록 저장
   - 문제 발생 시 추적 가능

2. **콘솔 로깅**: 표준 출력
   - 실행 중 상태 확인 가능

### 로그 레벨
- `INFO`: 정상 작동 정보
- `WARNING`: 경고 (일부 실패, 예상치 못한 결과)
- `ERROR`: 오류 (주요 기능 실패)

## 성능 고려사항 (Performance Considerations)

- **API 레이트 제한**: Chzzk와 Notion의 API 레이트 제한 준수
- **타임아웃**: 10초 타임아웃 설정으로 무한 대기 방지
- **배치 처리**: 여러 API 호출을 최소화하기 위해 배치 처리

## 보안 주의사항 (Security)

- **API 키 보호**: .env 파일은 Git에 커밋하지 않기
- **.env 파일 무시**: `.gitignore`에 `.env` 추가
- **환경 변수**: 배포 환경에서는 환경 변수로 API 키 설정

```bash
# .gitignore
.env
*.log
__pycache__/
.DS_Store
```

## 트러블슈팅 (Troubleshooting)

### Q: "NOTION_API_KEY 환경 변수가 설정되지 않았습니다" 에러
**A**: 
1. .env 파일이 존재하는지 확인
2. 파일에 NOTION_API_KEY가 올바르게 입력되었는지 확인
3. `python -c "import os; print(os.getenv('NOTION_API_KEY'))"` 명령어로 확인

### Q: "Notion 페이지 생성 실패" 에러
**A**:
1. API 키가 유효한지 확인
2. 데이터베이스에 인테그레이션 접근 권한이 있는지 확인
3. 데이터베이스 ID가 정확한지 확인 (collector.py의 KEYWORDS_DB_ID, BROADCASTS_DB_ID 확인)

### Q: Chzzk에서 스트림 데이터를 가져오지 못합니다
**A**:
1. 인터넷 연결 확인
2. Chzzk 서버 상태 확인
3. API 엔드포인트 변경 (스크립트에 여러 엔드포인트 포함)
4. User-Agent 확인 (일부 API는 봇 차단 가능)

### Q: 키워드 분류가 잘못됩니다
**A**:
1. collector.py의 GAME_KEYWORDS, ISSUE_KEYWORDS 수정
2. categorize_keyword() 함수 로직 개선
3. 사전 학습 모델(예: konlpy) 사용 고려

## 개선 사항 (Future Improvements)

- [ ] 더 정교한 한국어 자연어 처리 (konlpy 라이브러리 사용)
- [ ] 머신러닝을 활용한 키워드 자동 분류
- [ ] 시계열 분석으로 트렌드 자동 계산
- [ ] 데이터베이스 쿼리 최적화
- [ ] 비동기 처리로 성능 향상
- [ ] 웹 대시보드 추가
- [ ] 정기적인 자동 실행 스케줄러

## 라이선스 (License)

MIT License

## 작성자 (Author)

Chzzk Trend Collector Contributors

## 참고 (References)

- [Notion API Documentation](https://developers.notion.com/)
- [Chzzk Platform](https://chzzk.naver.com/)
- [Python requests Library](https://requests.readthedocs.io/)
