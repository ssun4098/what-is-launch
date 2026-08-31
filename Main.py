"""
캠퍼스 급식 알림 - 시작 파일

이 파일을 실행하면 됩니다:  python Main.py

전체 흐름
  1. 생활관 급식 가져오기        -> dormitory.py
  2. 학생회관 급식 가져오기      -> student_hall.py
  3. Slack 으로 보내기           -> slack_notifier.py

그 외
  config.py           설정값(주소, 파일 경로)
  utils.py            공통 도구(웹 요청, 글자 정리, 날짜)
  student_hall_post.py / student_hall_excel.py   학생회관 세부 처리
"""

import dormitory
import slack_notifier
import student_hall


def main():
    print("=" * 50)
    print("🍽️  캠퍼스 급식 정보 수집 시작")
    print("=" * 50)

    # ===== 1. 생활관 =====
    print("\n[1/2] 생활관 급식 처리 중...")
    dorm_menus = dormitory.get_dormitory_menus()
    if dorm_menus:
        dormitory.print_menus(dorm_menus)
    else:
        print("⚠️ 생활관 급식을 찾을 수 없습니다.")

    # ===== 2. 학생회관 =====
    print("\n[2/2] 학생회관 급식 처리 중...")
    hall_menus = student_hall.get_student_hall_menus()
    if not hall_menus:
        print("⚠️ 학생회관 급식을 찾을 수 없습니다.")

    # ===== 3. Slack 송신 (두 급식소를 한 메시지에 2단으로) =====
    if dorm_menus or hall_menus:
        print("\n📨 Slack 송신 중...")
        slack_notifier.send_menus(dorm_menus, hall_menus)
    else:
        print("⚠️ 송신할 급식 정보가 없습니다.")

    print("\n" + "=" * 50)
    print("✅ 모든 작업 완료!")
    print("=" * 50)


if __name__ == "__main__":
    main()