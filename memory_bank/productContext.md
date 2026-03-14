# Product Context

## 비즈니스 로직
- 입력: RSS URL, limit(기본 5)
- 플로우: RSS 최신 N건 수집 → Gemini로 요약문 생성 → items + summary 반환

## 제약 / 정책
- MVP: 단일 엔드포인트 POST /news/summarize. 확장 시 DESIGN.md 참고.
