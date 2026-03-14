# Project Brief

## 목적
RSS 기반 IT 뉴스룸 백엔드. 사용자가 RSS URL을 입력하면 최신 뉴스를 수집하고, Gemini API로 요약한 뒤 FastAPI로 JSON 응답을 제공한다. 초보자 교육용으로 구조를 단순하게 유지한다.

## 성공 기준
- POST /news/summarize로 RSS URL → 뉴스 목록 + 요약 JSON 반환
- routers / services 계층 분리, GEMINI_API_KEY 환경변수 사용
- DESIGN.md에 정의된 MVP 범위 내 동작
