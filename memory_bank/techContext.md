# Tech Context

## 기술 스택
- Python 3.9+
- FastAPI, uvicorn
- feedparser (RSS), google-generativeai (Gemini)
- pydantic, pydantic-settings, python-dotenv

## 환경 / 제약
- GEMINI_API_KEY는 .env에서 로드. 코드에 하드코딩 금지.

## 규칙
- routers: HTTP 요청/응답만. services: 비즈니스 로직.
- 설정은 config 모듈에서 환경변수로 읽기.
