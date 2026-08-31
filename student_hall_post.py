"""
학생회관 - 급식표 게시글 찾기

학교 게시판 목록에서 "이번 주 급식표" 게시글이 어느 것인지 골라내는 일만 담당합니다.
"""

import re
from datetime import datetime

from config import STUDENT_HALL_BASE_URL
from utils import clean_text

# 제목에서 기간을 찾아내는 규칙(정규식)
#   예: "2026.08.24(월)~08.28(금) 교직원&학생정식 메뉴입니다"
#   - 시작일에는 연도가 있지만 종료일에는 연도가 생략되는 경우가 많습니다.
#   - 일(day)을 '015' 처럼 3자리로 잘못 적은 게시글도 있어 1~3자리를 허용합니다.
TITLE_DATE_PATTERN = (
    r'(\d{4})\.(\d{1,2})\.(\d{1,3})\s*\([월화수목금토일]\)'
    r'\s*[~-]\s*'
    r'(?:(\d{4})\.)?(\d{1,2})\.(\d{1,3})'
)


def parse_title_date_range(title):
    """
    게시글 제목에서 급식 기간을 뽑아냅니다.

    성공하면 (시작일, 종료일), 읽을 수 없으면 None 을 돌려줍니다.
    """
    match = re.search(TITLE_DATE_PATTERN, title)
    if not match:
        return None

    start_year, start_month, start_day = int(match.group(1)), int(match.group(2)), int(match.group(3))
    end_year_text, end_month, end_day = match.group(4), int(match.group(5)), int(match.group(6))

    if end_year_text:
        end_year = int(end_year_text)
    elif end_month < start_month:
        end_year = start_year + 1  # 12월 ~ 1월처럼 해가 바뀌는 경우
    else:
        end_year = start_year

    try:
        start = datetime(start_year, start_month, start_day).date()
        end = datetime(end_year, end_month, end_day).date()
    except ValueError:
        return None  # 2026.02.31 처럼 날짜로 성립하지 않는 오타

    if end < start:
        return None

    return start, end


def collect_menu_posts(html):
    """
    목록 페이지에서 급식표 게시글들을 모읍니다.

    게시글 하나는 아래와 같은 딕셔너리입니다:
        {'bs_idx': '1234', 'title': '...', 'start': 날짜, 'end': 날짜, 'url': '...'}
    """
    posts = []

    for row in html.find_all('tr'):
        link = row.find('a', href=True)
        if not link:
            continue

        href = link['href']
        idx_match = re.search(r'bs_idx=(\d+)', href)
        if not idx_match:
            continue

        title = clean_text(link.get_text())
        date_range = parse_title_date_range(title)
        if not date_range:
            print(f"⚠️ 기간을 읽을 수 없는 게시글 건너뜀: {title}")
            continue

        posts.append({
            'bs_idx': idx_match.group(1),
            'title': title,
            'start': date_range[0],
            'end': date_range[1],
            # 일반 주소를 AJAX 주소로 바꿔야 본문만 깔끔하게 받아올 수 있습니다.
            'url': STUDENT_HALL_BASE_URL + href.replace('/bbs/?', '/bbs/bbs_ajax/?'),
        })

    return posts


def select_post_for_today(posts, today):
    """
    오늘 기준으로 어떤 게시글을 쓸지 고릅니다.

    1순위: 오늘이 기간 안에 들어있는 글   (미리 올라온 다음 주 글은 자연히 제외됩니다)
    2순위: 아직 시작 전인 글 중 가장 가까운 것  (주말에 다음 주 메뉴를 보기 위해)
    3순위: 이미 지난 글 중 가장 최근 것    (게시가 늦어졌을 때의 최후 수단)
    """
    current = [post for post in posts if post['start'] <= today <= post['end']]
    if current:
        return max(current, key=lambda post: post['start'])

    upcoming = [post for post in posts if post['start'] > today]
    if upcoming:
        selected = min(upcoming, key=lambda post: post['start'])
        print(f"ℹ️ 오늘({today})이 포함된 급식표가 없어 다음 기간 급식표를 사용합니다.")
        return selected

    past = [post for post in posts if post['end'] < today]
    if past:
        selected = max(past, key=lambda post: post['end'])
        print(f"⚠️ 최신 급식표가 아직 게시되지 않아 지난 급식표를 사용합니다: {selected['title']}")
        return selected

    return None
