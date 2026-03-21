"""
메인 메뉴 모듈
게임의 시작 화면과 메뉴 선택을 처리합니다.
"""

def show_main_menu():
    """메인 메뉴를 표시합니다."""
    print("\n" + "="*40)
    print("        SF 일상 시뮬레이션 게임")
    print("="*40)
    print("1. 게임 시작 (GUI 모드)")
    print("2. 종료 (Exit)")
    print("="*40)

def get_menu_choice():
    """사용자로부터 메뉴 선택을 입력받습니다."""
    try:
        choice = input("선택하세요 (1-4): ").strip()
        return choice
    except KeyboardInterrupt:
        return '4'  # 종료로 처리