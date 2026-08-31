"""
공통 도구 모음

여러 파일에서 똑같이 쓰는 작은 기능들(웹 페이지 가져오기, 글자 정리, 날짜 계산)을
여기에 모아두었습니다.
"""

import re
from datetime import datetime, timedelta

import requests
from bs4 import BeautifulSoup

from config import DAYS


def fetch_html(url):
    """웹 페이지를 가져와서 BeautifulSoup 객체로 돌려줍니다. 실패하면 None."""
    try:
        response = requests.get(url)
        return BeautifulSoup(response.text, 'html.parser')
    except Exception as e:
        print(f"❌ HTML 가져오기 실패: {e}")
        return None


def clean_text(text):
    """줄바꿈이나 연속된 공백을 공백 하나로 정리합니다."""
    return re.sub(r'\s+', ' ', str(text)).strip()


def get_day_name(date):
    """날짜를 받아 '월', '화' 같은 요일 이름을 돌려줍니다."""
    return DAYS[date.weekday()]


def get_today_and_tomorrow():
    """(오늘 날짜, 오늘 요일, 내일 날짜, 내일 요일) 을 돌려줍니다."""
    today = datetime.now()
    tomorrow = today + timedelta(days=1)
    return today, get_day_name(today), tomorrow, get_day_name(tomorrow)


def is_friday():
    """오늘이 금요일이면 True. (주말에는 다음 날 메뉴가 없어서 확인합니다)"""
    return datetime.now().weekday() == 4


def format_date_string(date):
    """날짜를 '2026-08-27 (목요일)' 형태의 글자로 만듭니다."""
    return date.strftime('%Y-%m-%d') + f" ({get_day_name(date)}요일)"
