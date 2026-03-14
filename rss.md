검토 의견을 적극 반영하여, 초보자가 구현 시 겪을 수 있는 모호함을 제거하고 예외 상황 처리를 명확히 한 [최종 수정본] 명세서입니다.

[명세서] RSS 기사 수집 함수: fetch_rss_items (v1.1)
1. 개요

이 함수는 주어진 RSS 피드 URL에서 최신 기사 정보를 수집합니다. 다양한 RSS 규격(RSS 2.0, Atom 등)에 유연하게 대응하고, 네트워크 에러나 데이터 누락 상황에서도 프로그램이 안전하게 동작하도록 설계되었습니다.

2. 환경 설정 및 준비

가상환경 권장: 프로젝트 폴더에서 가상환경 생성 후 진행

code
Bash
download
content_copy
expand_less
python -m venv venv
source venv/Scripts/activate  # Windows
# source venv/bin/activate    # Mac/Linux

필수 패키지: feedparser (설치: pip install feedparser)

권장 사항: 네트워크 타임아웃을 대비해 socket 라이브러리를 임포트하여 기본 타임아웃을 10초로 설정합니다.

3. 함수 시그니처
code
Python
download
content_copy
expand_less
def fetch_rss_items(feed_url: str, limit: int = 5) -> list[dict]:
4. 입력 데이터 정의 및 유효성 검사

feed_url (str):

공백이거나 빈 문자열인 경우, 즉시 빈 리스트([])를 반환합니다.

limit (int):

0 또는 음수가 입력되면 기본값인 5로 처리합니다.

최대 50개를 상한선으로 두어 과도한 리소스를 방지합니다.

5. 출력 데이터 스키마 (기사별 딕셔너리)

각 기사는 아래의 우선순위에 따라 데이터를 추출하며, 값이 없을 경우 기본값을 할당합니다.

항목	추출 우선순위 (Fallback)	기본값 (Missing)
title	title	"제목 없음"
link	link	빈 문자열 ("")
published	published → updated → created	빈 문자열 ("")
summary	summary → description	"내용 없음"

참고: published는 날짜 정규화 없이 문자열 그대로 반환합니다. (1단계 구현 기준)

6. 구현 로직 단계 (Step-by-Step)

입력값 검사: URL 공백 체크 및 limit 범위 보정.

피드 파싱: feedparser.parse(feed_url) 호출.

상태 확인 (Error Handling):

feed.status가 4xx 또는 5xx인 경우 에러 메시지 출력 후 빈 리스트 반환.

feed.bozo가 True이더라도 feed.entries에 데이터가 있다면 결과에 포함 (일부 파싱 에러 허용).

항목 추출:

feed.entries에서 limit 개수만큼 슬라이싱 ([:limit]).

반복문을 돌며 .get() 메서드를 활용해 안전하게 필드 추출.

결과 반환: 수집된 딕셔너리 리스트 반환.

7. 예외 처리 정책

네트워크/URL 에러: try-except 문으로 감싸고, 예외 발생 시 콘솔에 에러 로그를 출력한 뒤 빈 리스트 []를 반환합니다. (프로그램 중단 방지)

타임아웃: 피드 응답이 너무 느릴 경우(10초 이상)를 대비합니다.

8. 코드 구조 및 주석 가이드
code
Python
download
content_copy
expand_less
import feedparser
import socket

# 전역 타임아웃 설정 (10초)
socket.setdefaulttimeout(10)

def fetch_rss_items(feed_url, limit=5):
    """
    RSS 피드 주소로부터 최신 기사를 수집하여 리스트로 반환합니다.
    """
    # 1. 유효성 검사 (URL이 없거나 공백인 경우)
    if not feed_url or not feed_url.strip():
        return []

    # 2. limit 범위 조정 (0 이하일 때 5, 최대 50)
    if limit <= 0: limit = 5
    limit = min(limit, 50)

    try:
        # 3. 데이터 가져오기
        feed = feedparser.parse(feed_url)

        # 4. HTTP 상태 코드가 에러(4xx, 5xx)인 경우 처리
        if hasattr(feed, 'status') and feed.status >= 400:
            print(f"Error: HTTP {feed.status}")
            return []

        # 5. 결과 기사 가공
        results = []
        # feed.entries가 없을 경우를 대비해 getattr 사용 또는 직접 참조
        entries = getattr(feed, 'entries', [])
        
        for entry in entries[:limit]:
            item = {
                'title': entry.get('title', '제목 없음'),
                'link': entry.get('link', ''),
                # 우선순위에 따른 날짜 추출
                'published': entry.get('published') or entry.get('updated') or entry.get('created') or '',
                # 우선순위에 따른 요약 추출
                'summary': entry.get('summary') or entry.get('description') or '내용 없음'
            }
            results.append(item)
            
        return results

    except Exception as e:
        # 예상치 못한 모든 에러 처리
        print(f"An error occurred: {e}")
        return []
9. 초보자를 위한 팁

.get('key', 'default') 활용: 딕셔너리에 해당 키가 없을 때 에러를 내지 않고 기본값을 가져오는 아주 유용한 방법입니다.

or 연산자 활용: entry.get('a') or entry.get('b') 구문은 'a'가 비어있으면 'b'를 선택하게 하는 간단한 방법입니다.

슬라이싱: entries[:limit]는 리스트의 길이가 limit보다 작더라도 에러 없이 가능한 만큼만 가져옵니다.