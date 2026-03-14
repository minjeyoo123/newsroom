"""
Gemini API를 사용한 뉴스 요약 서비스 (교육용)

- 뉴스 목록을 받아 각 기사에 ai_summary, why_it_matters, keywords를 추가합니다.
- GEMINI_API_KEY 환경변수를 사용합니다.
- 실패 시 fallback 메시지를 반환합니다.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

# 프로젝트 루트(rss_newsroom_backend)의 .env 로드 (실행 경로와 무관하게 동작)
try:
    from dotenv import load_dotenv
    _env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_env_path)
except ImportError:
    pass

import google.generativeai as genai


# 환경변수에서 API 키와 모델 읽기
def _get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return key


def _get_model_name() -> str:
    # 유료 티어: gemini-2.0-flash (안정·빠름) / 무료: gemini-2.0-flash-exp
    return os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp").strip() or "gemini-2.0-flash-exp"


# 요약 실패 시 넣을 기본값
FALLBACK_SUMMARY = "요약을 생성하지 못했습니다."
FALLBACK_WHY = "분석을 생성하지 못했습니다."
FALLBACK_KEYWORDS = "키워드를 추출하지 못했습니다."


def _build_prompt(news_items: list[dict]) -> str:
    """뉴스 목록을 Gemini가 처리하기 쉬운 텍스트로 만듭니다."""
    lines = []
    for i, item in enumerate(news_items, start=1):
        title = item.get("title") or "제목 없음"
        link = item.get("link") or ""
        summary = item.get("summary") or item.get("description") or "내용 없음"
        published = item.get("published") or ""
        lines.append(f"[기사 {i}]\n제목: {title}\n링크: {link}\n발행: {published}\n요약/내용: {summary[:500]}")
    return "\n\n".join(lines)


def _parse_response(text: str, expected_count: int) -> list[dict] | None:
    """
    Gemini 응답 JSON을 파싱합니다.
    응답 형식: { "items": [ {"ai_summary": "...", "why_it_matters": "...", "keywords": "..."}, ... ] }
    """
    text = text.strip()
    # 마크다운 코드 블록 제거
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)

    try:
        data = json.loads(text)
        items = data.get("items") if isinstance(data, dict) else data
        if not isinstance(items, list) or len(items) != expected_count:
            return None
        result = []
        for obj in items:
            if not isinstance(obj, dict):
                return None
            result.append({
                "ai_summary": obj.get("ai_summary") or FALLBACK_SUMMARY,
                "why_it_matters": obj.get("why_it_matters") or FALLBACK_WHY,
                "keywords": obj.get("keywords") or FALLBACK_KEYWORDS,
            })
        return result
    except (json.JSONDecodeError, TypeError):
        return None


def summarize_news_items(news_items: list[dict]) -> list[dict]:
    """
    뉴스 목록 각 항목에 AI 요약 필드를 추가해 반환합니다.

    - 입력: 뉴스 딕셔너리 목록 (최소 title, link 등)
    - 출력: 각 항목에 ai_summary, why_it_matters, keywords가 추가된 새 목록 (원본 dict는 복사 후 필드만 추가)
    - 실패 시: 해당 필드에 fallback 메시지가 들어갑니다.
    """
    if not news_items:
        return []

    api_key = _get_api_key()
    if not api_key:
        return _apply_fallback_to_items(news_items)

    try:
        genai.configure(api_key=api_key)
        model_name = _get_model_name()
        system_instruction = """당신은 IT/테크 뉴스 분석가입니다.
주어진 기사 목록에 대해, **반드시 아래 JSON 형식만** 출력하세요. 다른 설명이나 마크다운은 넣지 마세요.

출력 형식 (JSON만):
{
  "items": [
    {
      "ai_summary": "이 기사의 핵심 내용을 2~3문장으로 요약",
      "why_it_matters": "이 뉴스가 중요한 이유를 1~2문장으로",
      "keywords": "쉼표로 구분한 키워드 3~5개 (예: AI, 규제, 한국)"
    }
  ]
}

기사가 N개면 items 배열 안에 정확히 N개의 객체가 있어야 합니다. 순서는 입력 기사 순서와 동일하게 유지하세요."""
        model = genai.GenerativeModel(model_name, system_instruction=system_instruction)
    except Exception:
        return _apply_fallback_to_items(news_items)

    user_content = _build_prompt(news_items)

    try:
        config = {"temperature": 0.3}
        # JSON 모드 지원 시 파싱 안정성 향상 (SDK/모델에 따라 미지원일 수 있음)
        try:
            config["response_mime_type"] = "application/json"
        except Exception:
            pass
        response = model.generate_content(
            user_content,
            generation_config=config,
            safety_settings={
                "HARM_CATEGORY_HARASSMENT": "BLOCK_NONE",
                "HARM_CATEGORY_HATE_SPEECH": "BLOCK_NONE",
                "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_NONE",
                "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_NONE",
            },
        )
        if not response or not response.text:
            return _apply_fallback_to_items(news_items)

        parsed = _parse_response(response.text, len(news_items))
        if not parsed:
            return _apply_fallback_to_items(news_items)

        # 원본 항목을 복사한 뒤 요약 필드만 추가
        result = []
        for item, summary_data in zip(news_items, parsed):
            new_item = dict(item)
            new_item["ai_summary"] = summary_data["ai_summary"]
            new_item["why_it_matters"] = summary_data["why_it_matters"]
            new_item["keywords"] = summary_data["keywords"]
            result.append(new_item)
        return result

    except Exception:
        return _apply_fallback_to_items(news_items)


def _apply_fallback_to_items(news_items: list[dict]) -> list[dict]:
    """실패 시 각 항목에 fallback 메시지를 넣어 반환합니다."""
    result = []
    for item in news_items:
        new_item = dict(item)
        new_item["ai_summary"] = FALLBACK_SUMMARY
        new_item["why_it_matters"] = FALLBACK_WHY
        new_item["keywords"] = FALLBACK_KEYWORDS
        result.append(new_item)
    return result
