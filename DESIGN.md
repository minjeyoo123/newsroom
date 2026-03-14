# RSS 기반 IT 뉴스룸 백엔드 — 설계안

- **스택**: FastAPI, RSS 파싱(feedparser), Gemini API
- **목적**: RSS URL 입력 → 최신 뉴스 수집 → Gemini 요약 → JSON 반환
- **대상**: 초보자 교육용, 유지보수 쉬운 구조

---

## 1. 추천 폴더 구조

```
rss_newsroom_backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 앱 진입점
│   ├── config.py            # 설정(환경변수 등)
│   ├── routers/
│   │   ├── __init__.py
│   │   └── news.py          # 뉴스 관련 HTTP 엔드포인트
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rss_service.py   # RSS 수집
│   │   └── summary_service.py  # Gemini 요약
│   └── schemas/
│       ├── __init__.py
│       └── news.py          # 요청/응답 모델 (Pydantic)
├── .env.example
├── requirements.txt
└── README.md
```

- **routers**: URL과 HTTP만 담당 (요청 파싱, 응답 반환).
- **services**: 비즈니스 로직 (RSS 가져오기, Gemini 호출).
- **schemas**: 요청/응답 형식 정의 (타입·검증).

---

## 2. 필요한 패키지 목록

```
# requirements.txt (RSS 뉴스룸 백엔드)

fastapi>=0.115.0
uvicorn[standard]>=0.32.0
feedparser>=6.0.0
httpx>=0.27.0
python-dotenv>=1.0.0
google-generativeai>=0.8.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
```

| 패키지 | 용도 |
|--------|------|
| fastapi | API 프레임워크 |
| uvicorn | ASGI 서버 (실행) |
| feedparser | RSS/Atom 피드 파싱 |
| httpx | HTTP 클라이언트 (필요 시 보조) |
| python-dotenv | .env에서 환경변수 로드 |
| google-generativeai | Gemini API 클라이언트 |
| pydantic / pydantic-settings | 스키마·설정 검증 |

---

## 3. 파일별 책임

| 파일 | 책임 |
|------|------|
| **app/main.py** | FastAPI 앱 생성, 라우터 등록, CORS 등 앱 전역 설정 |
| **app/config.py** | `GEMINI_API_KEY`, 기본 개수 등 환경변수 읽기 및 검증 |
| **app/routers/news.py** | `POST /news/summarize` 등 엔드포인트 정의, 요청 받아 서비스 호출 후 JSON 반환 |
| **app/services/rss_service.py** | RSS URL로 피드 fetch, 최신 N건 추출, 제목/링크/발행일 등 정규화 |
| **app/services/summary_service.py** | 뉴스 목록을 Gemini에 넘겨 요약문 생성 (한 건 또는 전체 요약) |
| **app/schemas/news.py** | 요청 스키마(예: `rss_url`, `limit`), 응답 스키마(뉴스 목록 + 요약) 정의 |

---

## 4. 구현 순서

1. **프로젝트 뼈대**
   - 폴더 생성, `requirements.txt`, `.env.example`, `app/__init__.py` 등
   - `app/config.py`: `GEMINI_API_KEY` 읽기
   - `app/main.py`: 빈 FastAPI 앱, `GET /health` 같은 간단한 엔드포인트

2. **스키마**
   - `app/schemas/news.py`: 요청(URL, limit), 응답(뉴스 항목, 요약) 모델

3. **RSS 서비스**
   - `app/services/rss_service.py`: feedparser로 URL 파싱, 최신 N건 반환

4. **요약 서비스**
   - `app/services/summary_service.py`: Gemini API 호출, 뉴스 목록 요약

5. **라우터 + 엔드포인트**
   - `app/routers/news.py`: 한 개 엔드포인트에서 RSS 수집 → 요약 → JSON 반환
   - `app/main.py`에 라우터 등록

6. **실행·문서**
   - `uvicorn app.main:app --reload`, README에 사용법 정리

---

## 5. 최소 MVP 기준 엔드포인트 설계

### 엔드포인트 1개로 MVP

| 항목 | 내용 |
|------|------|
| **메서드·경로** | `POST /news/summarize` |
| **요청 Body** | `{ "rss_url": "https://...", "limit": 5 }` (limit 기본값 5) |
| **동작** | 1) RSS에서 최신 `limit`건 수집 2) Gemini로 요약 3) 수집 결과 + 요약문 반환 |
| **응답 예시** | 아래 JSON |

**요청 예시**

```json
{
  "rss_url": "https://feeds.feedburner.com/example-tech",
  "limit": 5
}
```

**응답 예시 (200)**

```json
{
  "items": [
    {
      "title": "기사 제목",
      "link": "https://...",
      "published": "2025-03-14T10:00:00Z"
    }
  ],
  "summary": "Gemini가 생성한 5건 뉴스 요약문..."
}
```

**에러**
- `422`: 요청 스키마 오류 (rss_url 누락 등)
- `502`: RSS fetch 실패 또는 Gemini API 오류 시, 메시지와 함께 에러 반환

---

## 6. (선택) 추가 엔드포인트

- `GET /news/feed?rss_url=...&limit=5` — 요약 없이 RSS만 반환 (디버깅·확장용)
- `GET /health` — 서버 상태 확인

이 설계안을 기준으로 단계별로 구현하면 됩니다.
