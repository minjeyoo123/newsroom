"""
API 요청/응답 스키마 (Pydantic)
"""

from typing import List, Optional

from pydantic import BaseModel, Field


class NewsroomRequest(BaseModel):
    """RSS 뉴스룸 요청 본문"""

    feed_url: str = Field(..., description="RSS 피드 URL")
    limit: int = Field(default=5, description="가져올 기사 최대 개수", ge=1, le=50)


class NewsItem(BaseModel):
    """기사 한 건 (RSS 필드 + AI 요약 필드)"""

    title: str = Field(..., description="기사 제목")
    link: str = Field(default="", description="기사 원문 링크")
    published: Optional[str] = Field(default=None, description="발행일 시각 문자열")
    summary: Optional[str] = Field(default=None, description="기사 요약/내용")
    ai_summary: Optional[str] = Field(default=None, description="AI 생성 요약")
    why_it_matters: Optional[str] = Field(default=None, description="AI: 이 뉴스가 중요한 이유")
    keywords: Optional[List[str]] = Field(default=None, description="AI: 키워드 목록")


class NewsroomResponse(BaseModel):
    """RSS 뉴스룸 응답 본문"""

    items: List[NewsItem] = Field(default_factory=list, description="기사 목록")
