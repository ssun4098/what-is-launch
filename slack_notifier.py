"""
Slack 전송

모아온 급식 정보를 Slack 메시지 모양으로 만들어 보냅니다.
"""

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from config import SLACK_BOT_TOKEN, SLACK_CHANNEL_ID
from utils import format_date_string, get_today_and_tomorrow, is_friday

# 급식소 이름 아래에 깔아주는 구분선.
# Slack 메시지에는 글자 크기를 바꾸는 기능이 없어서,
# 굵게(*이름*) + 구분선 + 빈 줄 로 이름이 도드라져 보이게 합니다.
RULE_TODAY = "━━━━━━━━━━━"      # 오늘 (진한 선)
RULE_TOMORROW = "───────────"   # 내일 미리보기 (연한 선)

DORM_LABEL = ("🏠", "생활관")
HALL_LABEL = ("🏫", "학생회관")


def send_menus(dorm_menus, hall_menus):
    """생활관 / 학생회관 급식을 2단으로 묶어 Slack 에 보냅니다."""
    if not SLACK_BOT_TOKEN or not SLACK_CHANNEL_ID:
        print("❌ SLACK_BOT_TOKEN 또는 SLACK_CHANNEL_ID가 설정되지 않았습니다.")
        return False

    today, today_day, _tomorrow, tomorrow_day = get_today_and_tomorrow()
    blocks = _build_blocks(dorm_menus, hall_menus, today, today_day, tomorrow_day)

    try:
        client = WebClient(token=SLACK_BOT_TOKEN)
        response = client.chat_postMessage(
            channel=SLACK_CHANNEL_ID,
            text=f"🍽️ 오늘의 급식 ({format_date_string(today)})",  # 알림에 뜨는 예비 문구
            blocks=blocks,
        )
        print(f"✅ Slack 메시지 송신 성공! (Timestamp: {response['ts']})")
        return True

    except SlackApiError as e:
        print(f"❌ Slack API 에러: {e.response['error']}")
        return False
    except Exception as e:
        print(f"❌ 에러 발생: {e}")
        return False


def _build_blocks(dorm_menus, hall_menus, today, today_day, tomorrow_day):
    """Slack 메시지의 내용(blocks)을 만듭니다."""
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"🍽️ 오늘의 급식 · {today.strftime('%m월 %d일')} ({today_day})",
                "emoji": True,
            },
        },
        _two_column_section(
            _menu_column(DORM_LABEL, dorm_menus, today_day, is_today=True),
            _menu_column(HALL_LABEL, hall_menus, today_day, is_today=True),
        ),
    ]

    # 금요일에는 내일(토요일) 급식이 없으므로 미리보기를 붙이지 않습니다.
    if not is_friday():
        blocks += [
            {"type": "divider"},
            {
                "type": "context",
                "elements": [
                    {"type": "mrkdwn", "text": f"🔜 내일 ({tomorrow_day}) 미리보기"}
                ],
            },
            _two_column_section(
                _menu_column(DORM_LABEL, dorm_menus, tomorrow_day),
                _menu_column(HALL_LABEL, hall_menus, tomorrow_day),
            ),
        ]

    return blocks


def _two_column_section(left_text, right_text):
    """왼쪽/오른쪽 2단으로 보여주는 블록을 만듭니다."""
    return {
        "type": "section",
        "fields": [
            {"type": "mrkdwn", "text": left_text},
            {"type": "mrkdwn", "text": right_text},
        ],
    }


def _menu_column(label, menus, day, is_today=False):
    """
    한 급식소의 하루치 메뉴를 한 칸(컬럼)짜리 글자로 만듭니다.

    label    : ('🏠', '생활관') 처럼 (이모지, 이름) 짝
    is_today : 오늘 메뉴면 True. 구분선을 진하게 하고 메뉴도 굵게 씁니다.
    """
    emoji, name = label
    rule = RULE_TODAY if is_today else RULE_TOMORROW

    # 이름을 굵게 + 앞뒤 공백으로 띄우고, 아래에 구분선과 빈 줄을 넣어 눈에 띄게 합니다.
    header = f"{emoji}  *{name}*\n{rule}\n"

    items = menus.get(day) or []
    if not items:
        return f"{header}\n_메뉴 없음_"

    lines = [f"• *{menu}*" if is_today else f"• {menu}" for menu in items]
    return header + "\n" + "\n".join(lines)
