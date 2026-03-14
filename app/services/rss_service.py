"""
RSS 피드에서 기사 목록을 수집하는 서비스 (rss.md 명세 기준)
"""

import feedparser


def fetch_rss_items(feed_url: str, limit: int = 5) -> list[dict]:
    """
    RSS 피드 URL에서 최신 기사 정보를 수집합니다.

    - feed_url: RSS 피드 주소
    - limit: 가져올 최대 개수 (1~50 권장)
    - 반환: list[dict], 각 dict는 title, link, published, summary 포함
    """
    if not (feed_url or "").strip():
        return []
    limit = max(1, min(50, limit)) if isinstance(limit, int) else 5

    try:
        feed = feedparser.parse(feed_url)
    except Exception:
        return []

    if getattr(feed, "status", 0) and 400 <= feed.status < 600:
        return []
    entries = getattr(feed, "entries", None) or []
    entries = entries[:limit]

    results = []
    for entry in entries:
        published = (
            entry.get("published")
            or entry.get("updated")
            or entry.get("created")
            or ""
        )
        summary = entry.get("summary") or entry.get("description") or "내용 없음"
        results.append({
            "title": entry.get("title") or "제목 없음",
            "link": entry.get("link") or "",
            "published": published if isinstance(published, str) else str(published),
            "summary": summary if isinstance(summary, str) else (summary.get("value", "내용 없음") if isinstance(summary, dict) else "내용 없음"),
        })
    return results
