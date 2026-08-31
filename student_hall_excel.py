"""
학생회관 - 엑셀 급식표 내려받기 / 읽기

게시글에 첨부된 엑셀 파일을 내려받고, 그 안에서 요일별 메뉴를 뽑아냅니다.
"""

import json
import os
from datetime import datetime

import pandas as pd
import requests

from config import (
    STUDENT_HALL_BASE_URL,
    STUDENT_HALL_EXCEL_PATH,
    STUDENT_HALL_META_PATH,
)
from utils import clean_text, fetch_html

# 엑셀 파일에서 메뉴가 적힌 위치
#   D6~H6 : 월~금 날짜
#   D7~H14: 요일별 메뉴 (한 요일당 8칸)
# pandas 는 0부터 세므로 엑셀의 7행 = 6, D열 = 3 이 됩니다.
MENU_FIRST_ROW = 6
MENU_LAST_ROW = 13
WEEKDAY_COLUMNS = {'월': 3, '화': 4, '수': 5, '목': 6, '금': 7}


# ===== 메모 파일 (어느 게시글 엑셀을 받아뒀는지 기록) =====

def load_meta():
    """받아둔 엑셀의 출처 정보를 읽습니다. 없으면 빈 딕셔너리."""
    if not os.path.exists(STUDENT_HALL_META_PATH):
        return {}
    try:
        with open(STUDENT_HALL_META_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_meta(post):
    """방금 내려받은 엑셀의 출처 정보를 저장합니다."""
    meta = {
        'bs_idx': post['bs_idx'],
        'title': post['title'],
        'start': post['start'].isoformat(),
        'end': post['end'].isoformat(),
        'downloaded_at': datetime.now().isoformat(timespec='seconds'),
    }
    with open(STUDENT_HALL_META_PATH, 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


# ===== 다운로드 =====

def download_excel(detail_url):
    """게시글 상세 페이지에 첨부된 엑셀 파일을 내려받습니다. 성공하면 True."""
    try:
        detail_html = fetch_html(detail_url)
        if not detail_html:
            return False

        # 첨부파일 목록은 <ul id="file_list"> 안에 있고, 첫 번째 링크가 엑셀입니다.
        file_list = detail_html.find('ul', id='file_list')
        if not file_list:
            print("❌ 파일 목록을 찾을 수 없습니다.")
            return False

        excel_link = file_list.find('a', href=True)
        if not excel_link:
            print("❌ 엑셀 다운로드 링크를 찾을 수 없습니다.")
            return False

        download_url = STUDENT_HALL_BASE_URL + excel_link['href']
        print(f"📄 엑셀 파일 링크: {excel_link.get_text(strip=True)}")
        print(f"📥 엑셀 파일 다운로드 중: {download_url}")

        response = requests.get(download_url)
        if response.status_code != 200:
            print(f"❌ 다운로드 실패: HTTP {response.status_code}")
            return False

        with open(STUDENT_HALL_EXCEL_PATH, 'wb') as f:
            f.write(response.content)

        print(f"✅ 엑셀 파일 다운로드 완료: {STUDENT_HALL_EXCEL_PATH}")
        return True

    except Exception as e:
        print(f"❌ 엑셀 다운로드 실패: {e}")
        return False


# ===== 파싱 =====

def parse_excel():
    """
    내려받은 엑셀에서 요일별 메뉴를 뽑아냅니다.

    돌려주는 값 예시:
        {'월': ['쌀밥', '미역국', ...], '화': [...], ...}
    """
    if not os.path.exists(STUDENT_HALL_EXCEL_PATH):
        print("❌ 엑셀 파일이 없습니다.")
        return {}

    try:
        print("📂 엑셀 파일 파싱 중...")
        # header=None : 첫 줄을 제목으로 여기지 말고 그대로 읽어달라는 뜻
        df = pd.read_excel(STUDENT_HALL_EXCEL_PATH, header=None)

        menus = {}
        for day, column in WEEKDAY_COLUMNS.items():
            menu_items = []
            for row in range(MENU_FIRST_ROW, MENU_LAST_ROW + 1):
                cell_value = df.iloc[row, column]
                if pd.isna(cell_value):  # 빈 칸은 건너뜁니다
                    continue
                menu_text = clean_text(cell_value)
                if menu_text:
                    menu_items.append(menu_text)
            menus[day] = menu_items

        print(f"✅ 엑셀 파싱 완료: {list(menus.keys())} 요일 추출됨")
        return menus

    except Exception as e:
        print(f"❌ 엑셀 파싱 실패: {e}")
        return {}
