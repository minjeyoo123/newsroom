# System Patterns

## 아키텍처
- app/main.py: FastAPI 앱, 라우터 등록
- app/routers/: 엔드포인트 정의, 서비스 호출
- app/services/: RSS 수집, Gemini 요약
- app/schemas/: Pydantic 요청/응답 모델
- app/config.py: 환경변수 기반 설정

## 패턴
- 한 엔드포인트에서 RSS 서비스 → 요약 서비스 순 호출 후 JSON 반환.
