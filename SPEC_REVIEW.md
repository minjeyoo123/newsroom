# 명세서 검토 및 제안 (DESIGN.md 기준)

## 1. 명세서 검토 요약

| 항목 | 평가 | 비고 |
|------|------|------|
| **목적·범위** | ✅ 명확 | RSS URL → 수집 → Gemini 요약 → JSON. MVP 한 개 엔드포인트로 적절함. |
| **폴더 구조** | ✅ 적합 | routers / services / schemas 분리로 초보자도 역할 파악 쉬움. |
| **패키지** | ✅ 충분 | fastapi, feedparser, google-generativeai 등 필수 포함. httpx는 선택으로 두어도 됨. |
| **엔드포인트** | ✅ 구체적 | POST /news/summarize, 요청/응답 예시·에러 코드까지 정의됨. |
| **보완 제안** | — | config에서 `limit` 기본값 등 한 곳에서 관리하면 좋음. 에러 시 상세 메시지(필드) 형식 정하면 좋음. |

**결론**: 현재 명세로 구현 가능. 아래는 그대로 쓰기 좋은 **프로젝트 구조**와 **패키지 목록** 정리본.

---

## 2. 제안: 프로젝트 구조

```
rss_newsroom_backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 앱, 라우터 등록
│   ├── config.py            # GEMINI_API_KEY, DEFAULT_LIMIT 등
│   ├── routers/
│   │   ├── __init__.py
│   │   └── news.py          # POST /news/summarize
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rss_service.py   # RSS fetch, 최신 N건
│   │   └── summary_service.py  # Gemini 요약
│   └── schemas/
│       ├── __init__.py
│       └── news.py          # SummarizeRequest, SummarizeResponse
├── .env.example
├── .gitignore
├── requirements.txt
├── DESIGN.md
├── SPEC_REVIEW.md
└── README.md
```

- **routers**: HTTP만 (요청 파싱 → 서비스 호출 → 응답).
- **services**: RSS 수집·Gemini 요약 등 비즈니스 로직.
- **schemas**: Pydantic으로 요청/응답 타입·검증.

---

## 3. 제안: 필요한 패키지 (requirements.txt)

```text
# RSS 뉴스룸 백엔드 — 필수
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
feedparser>=6.0.0
python-dotenv>=1.0.0
google-generativeai>=0.8.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
```

| 패키지 | 용도 |
|--------|------|
| fastapi | API 프레임워크 |
| uvicorn | ASGI 서버 실행 |
| feedparser | RSS/Atom 파싱 |
| python-dotenv | .env 로드 |
| google-generativeai | Gemini API |
| pydantic | 요청/응답 모델 |
| pydantic-settings | config 검증 (환경변수) |

**선택**  
- `httpx`: RSS URL을 직접 HTTP로 가져와야 할 때만 사용. feedparser가 URL만 받으면 자체 fetch하므로 MVP에서는 생략 가능.

---

## 4. 구현 시 참고

- **설정**: `config.py`에서 `GEMINI_API_KEY` 필수, `DEFAULT_LIMIT=5` 등 한 곳에서 관리.
- **에러**: 502 시 `{"detail": "RSS fetch failed: ..."}` 형태로 메시지 포함하면 디버깅에 유리.
- **순서**: config → schemas → rss_service → summary_service → routers → main (DESIGN.md 4절과 동일).

이 구조와 패키지로 DESIGN.md 명세를 그대로 구현하면 됩니다.
