# 캠퍼스 급식 알림 🍽️

광주대학교 **생활관**과 **학생회관**의 오늘·내일 중식 메뉴를 자동으로 모아
Slack 채널에 한 장의 메시지로 보내주는 파이썬 스크립트입니다.

```
학교 홈페이지 (HTML)  ─┐
                       ├─►  메뉴 정리  ─►  Slack 메시지 (2단 구성)
학생회관 급식표 (XLSX) ─┘
```

실제로 Slack 에 올라가는 메시지는 이런 모습입니다.

![Slack 급식 알림 메시지 예시](img.png)

---

## 준비하기

### 1. 필요한 패키지 설치

```bash
pip install requests beautifulsoup4 pandas openpyxl slack_sdk python-dotenv
```

| 패키지 | 쓰임새 |
| --- | --- |
| `requests`, `beautifulsoup4` | 학교 홈페이지 HTML 가져오기 / 파싱 |
| `pandas`, `openpyxl` | 학생회관 급식표 엑셀(.xlsx) 읽기 |
| `slack_sdk` | Slack 메시지 전송 |
| `python-dotenv` | `.env` 파일에서 토큰 읽기 |

### 2. `.env` 파일 만들기

`campus_meal` 폴더 안에 `.env` 파일을 만들고 아래 두 값을 채웁니다.

```env
SLACK_BOT_TOKEN=xoxb-...        # Slack 앱의 Bot User OAuth Token
SLACK_CHANNEL_ID=C0XXXXXXXXX    # 메시지를 보낼 채널 ID
```

> Slack 앱에는 `chat:write` 권한이 필요하고, 봇을 해당 채널에 초대해 두어야 합니다.
> `.env` 는 토큰이 들어 있으니 외부에 공유하거나 저장소에 올리지 마세요.

---

## 실행하기

```bash
cd campus_meal
python Main.py
```

실행하면 다음 순서로 동작합니다.

1. **생활관** 주간 식단표 HTML에서 `중식` 줄을 읽어옵니다.
2. **학생회관** 게시판에서 오늘이 포함된 기간의 급식표 게시글을 찾아
   첨부 엑셀을 내려받고(이미 받아둔 것이면 건너뜀) 요일별 메뉴를 뽑아냅니다.
3. 두 급식소를 **왼쪽/오른쪽 2단**으로 묶어 Slack에 보냅니다.
   금요일이 아니면 아래에 *내일 미리보기* 가 함께 붙습니다.

---

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| [Main.py](Main.py) | 시작 파일. 전체 흐름을 순서대로 호출합니다. |
| [config.py](config.py) | 주소·파일 경로·Slack 토큰 등 설정값 모음 |
| [utils.py](utils.py) | 공통 도구 (웹 요청, 글자 정리, 요일/날짜 계산) |
| [dormitory.py](dormitory.py) | 생활관 식단표 HTML 파싱 |
| [student_hall.py](student_hall.py) | 학생회관 처리 전체 흐름 (게시글 확인 → 엑셀 → 파싱) |
| [student_hall_post.py](student_hall_post.py) | 게시판 목록에서 이번 주 급식표 게시글 고르기 |
| [student_hall_excel.py](student_hall_excel.py) | 급식표 엑셀 다운로드 및 요일별 메뉴 추출 |
| [slack_notifier.py](slack_notifier.py) | Slack 메시지(blocks) 구성 및 전송 |

실행 중 자동으로 만들어지는 파일:

- `student_hall_menu.xlsx` — 내려받은 학생회관 급식표
- `student_hall_menu.meta.json` — 어느 게시글의 급식표를 받아뒀는지 기록 (중복 다운로드 방지)

---

## 동작 상세

### 학생회관 급식표 게시글 선택 규칙

게시글 제목(예: `2026.08.24(월)~08.28(금) 교직원&학생정식 메뉴입니다`)에서
기간을 읽어낸 뒤 오늘 날짜와 비교해 다음 우선순위로 고릅니다.

1. 오늘이 기간 안에 들어 있는 게시글
2. 아직 시작 전인 게시글 중 가장 가까운 것 *(주말에 다음 주 메뉴 보기)*
3. 이미 지난 게시글 중 가장 최근 것 *(게시가 늦어졌을 때의 최후 수단)*

### 엑셀에서 메뉴를 읽는 위치

급식표 엑셀은 고정된 서식을 사용합니다.

- `D6~H6` : 월~금 날짜
- `D7~H14` : 정식 (한 요일당 8칸)
- `D15~H16` : 푸드 단품 (한 요일당 2칸, 없는 날은 `-`)
- `D17~H17` : 푸드 상시 (한 요일당 1칸, 매일 같은 메뉴)

정식 / 푸드 단품 / 푸드 상시는 서로 다른 코너라서, Slack 메시지에도
`〔정식〕` `〔푸드 단품〕` `〔푸드 상시〕` 로 나뉘어 표시됩니다.

서식이 바뀌면 [student_hall_excel.py](student_hall_excel.py) 위쪽의
`MENU_SECTIONS`, `WEEKDAY_COLUMNS` 값을 수정하면 됩니다.

---

## 문제가 생기면

| 증상 | 확인할 점 |
| --- | --- |
| `SLACK_BOT_TOKEN 또는 SLACK_CHANNEL_ID가 설정되지 않았습니다` | `.env` 파일 위치(= `campus_meal` 폴더 안)와 변수 이름 확인 |
| `mealTable을 찾을 수 없습니다` | 생활관 홈페이지 구조가 바뀌었을 수 있음 → `dormitory.py` 확인 |
| `급식표 게시글을 찾을 수 없습니다` | `config.py` 의 `STUDENT_HALL_LIST_URL` 확인 |
| 메뉴가 이상하게 나옴 | 엑셀 서식이 바뀌었을 수 있음 → 위 "엑셀에서 메뉴를 읽는 위치" 참고 |
| 급식표가 갱신되지 않음 | `student_hall_menu.meta.json` 을 지우고 다시 실행 |
