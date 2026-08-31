"""
생활관 급식

생활관 홈페이지의 주간 식단 표(HTML)에서 '중식' 줄만 읽어옵니다.
"""

from config import DAYS, DORMITORY_URL
from utils import clean_text, fetch_html


def get_dormitory_menus():
    """
    생활관 중식 메뉴를 가져옵니다.

    돌려주는 값 예시:
        {'월': ['된장국', '제육볶음'], '화': [...], ...}
    """
    html = fetch_html(DORMITORY_URL)
    return parse_lunch_menu(html)


def parse_lunch_menu(html):
    """식단 표 HTML 에서 요일별 중식 메뉴를 뽑아냅니다."""
    lunch_menus = {}

    if not html:
        return lunch_menus

    table = html.find('table', class_='mealTable')
    if not table:
        print("⚠️ mealTable을 찾을 수 없습니다.")
        return lunch_menus

    lunch_row = _find_lunch_row(table)
    if not lunch_row:
        print("⚠️ 중식 행을 찾을 수 없습니다.")
        return lunch_menus

    # 중식 줄의 칸(td)들이 왼쪽부터 월, 화, 수... 순서로 들어 있습니다.
    cells = lunch_row.find_all('td', class_='mealTable-cell')
    for index, cell in enumerate(cells):
        if index < len(DAYS):
            lunch_menus[DAYS[index]] = _extract_menu_from_cell(cell)

    return lunch_menus


def _find_lunch_row(table):
    """표에서 '중식' 이라고 적힌 줄(tr)을 찾습니다. (없으면 None)"""
    for row in table.find_all('tr'):
        meal_type = row.find('th', class_='mealTable-cat')
        if meal_type and meal_type.get_text(strip=True) == '중식':
            return row
    return None


def _extract_menu_from_cell(cell):
    """표의 한 칸에서 메뉴 이름들을 목록으로 뽑아냅니다."""
    menu_list = cell.find('ul', class_='mealList')
    if not menu_list:
        return []
    return [clean_text(item.get_text()) for item in menu_list.find_all('li')]


def print_menus(lunch_menus):
    """터미널에 중식 메뉴를 보기 좋게 출력합니다."""
    print("【 중식 】")
    for day, menus in lunch_menus.items():
        print(f"{day}요일: {', '.join(menus)}")
