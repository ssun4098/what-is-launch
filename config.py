"""
설정 파일

URL, 파일 경로처럼 "값만 적어두는" 것들을 여기에 모았습니다.
나중에 주소나 파일 이름이 바뀌면 이 파일만 고치면 됩니다.
"""

import os

from dotenv import load_dotenv

# .env 파일에 적어둔 값(SLACK_BOT_TOKEN 등)을 읽어옵니다.
load_dotenv()


# 이 파일이 있는 폴더의 경로.
# 어느 위치에서 실행하든 엑셀 파일을 같은 폴더에서 찾도록 하기 위해 사용합니다.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ===== 생활관 =====
DORMITORY_URL = "https://dorm.gwangju.ac.kr/?d=weekly-menu"


# ===== 학생회관 =====
# 급식표 게시글 목록을 주는 주소 (AJAX 라서 표 데이터만 깔끔하게 옵니다)
STUDENT_HALL_LIST_URL = "https://www.gwangju.ac.kr/bbs/bbs_ajax/?b_id=gwangju_jinwol_rm&mn=553"
STUDENT_HALL_BASE_URL = "https://www.gwangju.ac.kr"

# 다운로드한 급식표 엑셀 파일
STUDENT_HALL_EXCEL_PATH = os.path.join(BASE_DIR, "student_hall_menu.xlsx")
# 그 엑셀이 "어느 게시글 / 어느 기간" 것인지 적어두는 메모 파일
STUDENT_HALL_META_PATH = os.path.join(BASE_DIR, "student_hall_menu.meta.json")


# ===== 공통 =====
# datetime 의 weekday() 는 월요일이 0, 일요일이 6 입니다. 그 순서에 맞춘 목록입니다.
DAYS = ['월', '화', '수', '목', '금', '토', '일']


# ===== Slack =====
SLACK_BOT_TOKEN = os.getenv('SLACK_BOT_TOKEN')
SLACK_CHANNEL_ID = os.getenv('SLACK_CHANNEL_ID')
