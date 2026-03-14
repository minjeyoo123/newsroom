"""
RSS 뉴스룸 백엔드 진입점 (교육용)

이 파일이 실행되면 FastAPI 앱이 만들어지고, 등록된 라우터를 통해
GET /health, POST /summarize 같은 엔드포인트를 제공합니다.

실행: uvicorn app.main:app --reload
"""

from fastapi import FastAPI

# news 라우터를 가져옵니다. (GET /health, POST /summarize 가 정의되어 있음)
from app.routers import news_router

# FastAPI 앱 인스턴스 생성
# - title: Swagger UI 등에 표시되는 API 제목
# - description: API 설명 (선택)
app = FastAPI(
    title="My Newsroom API",
    description="RSS 피드를 수집하고 AI로 요약하는 교육용 API입니다.",
)

# news 라우터를 앱에 등록합니다.
# prefix="" 이므로 경로는 그대로 /health, /summarize 가 됩니다.
# 예: prefix="/api" 로 하면 /api/health, /api/summarize 가 됩니다.
app.include_router(news_router, prefix="")
