from modules.menu import show_main_menu, get_menu_choice
from modules.new_game import handle_new_game, initialize_new_game
from modules.load_game import handle_load_game
from modules.settings import handle_settings
from modules.gui_manager import launch_gui_with_engine
from engine import GameEngine
import os


def main():
    while True:
        show_main_menu()
        choice = get_menu_choice()

        if choice == '1':
            # GUI 모드로 게임 시작
            launch_gui_with_engine(None, is_new_game=None)  # 슬롯 선택부터 시작

        elif choice == '2':
            print("\n게임을 종료합니다.")
            break

        else:
            print("잘못된 선택입니다. 1-2 사이의 숫자를 입력하세요.")

if __name__ == "__main__":
    main()