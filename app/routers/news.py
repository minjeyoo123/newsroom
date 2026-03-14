"""
뉴스룸 API 라우터: health, summarize
"""

from fastapi import APIRouter, HTTPException

from app.schemas import NewsroomRequest, NewsroomResponse, NewsItem
from app.services.rss_service import fetch_rss_items
from app.services.summary_service import summarize_news_items


router = APIRouter(tags=["news"])


def _dict_to_news_item(d: dict) -> NewsItem:
    """서비스 레이어 dict를 NewsItem 스키마로 변환. keywords는 str이면 list로 변환."""
    keywords = d.get("keywords")
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",") if k.strip()] or None
    elif not isinstance(keywords, list):
        keywords = None
    return NewsItem(
        title=d.get("title") or "제목 없음",
        link=d.get("link") or "",
        published=d.get("published"),
        summary=d.get("summary"),
        ai_summary=d.get("ai_summary"),
        why_it_matters=d.get("why_it_matters"),
        keywords=keywords,
    )


@router.get("/health")
def health():
    """서버 상태 확인."""
    return {"status": "ok"}


@router.post("/summarize", response_model=NewsroomResponse)
def summarize(request: NewsroomRequest) -> NewsroomResponse:
    """
    RSS URL로 기사 수집 후 Gemini로 요약해 반환합니다.
    순서: fetch_rss_items -> summarize_news_items
    """
    items = fetch_rss_items(request.feed_url, request.limit)
    if not items:
        return NewsroomResponse(items=[])
    summarized = summarize_news_items(items)
    return NewsroomResponse(
        items=[_dict_to_news_item(s) for s in summarized]
    )
