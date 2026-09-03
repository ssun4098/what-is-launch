"""
학생회관 급식 (전체 흐름)

'게시글 찾기'(student_hall_post.py)와 '엑셀 처리'(student_hall_excel.py)를
순서대로 불러서 최종 메뉴를 만들어 주는 파일입니다.
"""

import os
from datetime import datetime

import student_hall_excel as excel
import student_hall_post as post_finder
from config import STUDENT_HALL_EXCEL_PATH, STUDENT_HALL_LIST_URL
from utils import fetch_html


def get_student_hall_menus():
    """
    학생회관 요일별 메뉴를 가져옵니다.

    메뉴는 '정식' / '푸드 단품' / '푸드 상시' 구분별로 나뉘어 있습니다.

    돌려주는 값 예시:
        {'화': {'정식': ['쌀밥', '고소한 시래기된장국', ...],
                '푸드 단품': ['우동&불닭볼카츠', '통소세지오므라이스'],
                '푸드 상시': ['라면 / 라면정식 / 제육덮밥 / 돈까스']},
         '수': {...}, ...}
    """
    ensure_excel_is_up_to_date()
    return excel.parse_excel()


def ensure_excel_is_up_to_date():
    """
    오늘 기준으로 올바른 급식표 엑셀을 준비합니다.

    - 목록에서 오늘이 포함된 기간의 게시글을 고릅니다.
    - 이미 그 게시글의 파일을 받아뒀다면 다시 받지 않습니다.
    - 기간이 바뀌었거나 파일이 없으면 새로 받습니다.
    """
    try:
        today = datetime.now().date()

        html = fetch_html(STUDENT_HALL_LIST_URL)
        if not html:
            return False

        posts = post_finder.collect_menu_posts(html)
        if not posts:
            print("❌ 급식표 게시글을 찾을 수 없습니다.")
            return False

        post = post_finder.select_post_for_today(posts, today)
        if not post:
            print("❌ 사용할 급식표를 찾을 수 없습니다.")
            return False

        print(f"📋 대상 급식표: {post['title']} ({post['start']} ~ {post['end']})")

        # 이미 같은 게시글의 파일을 받아뒀는지 확인
        meta = excel.load_meta()
        if os.path.exists(STUDENT_HALL_EXCEL_PATH) and meta.get('bs_idx') == post['bs_idx']:
            print("✅ 이미 받아둔 급식표입니다. 다운로드를 건너뜁니다.")
            return True

        if meta.get('bs_idx'):
            print(f"🔄 새로운 급식표가 올라왔습니다. (이전: {meta.get('title')})")

        print("📥 학생회관 급식표 다운로드 중...")
        if not excel.download_excel(post['url']):
            return False

        excel.save_meta(post)
        return True

    except Exception as e:
        print(f"❌ 급식표 확인 실패: {e}")
        return False
