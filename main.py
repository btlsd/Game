from modules.menu import show_main_menu, get_menu_choice
from modules.new_game import handle_new_game
from modules.load_game import handle_load_game
from modules.settings import handle_settings
from modules.gui_manager import launch_gui_with_engine
from engine import GameEngine


def main():
    while True:
        show_main_menu()
        choice = get_menu_choice()

        if choice == '1':
            handle_new_game()
        elif choice == '2':
            handle_load_game()
        elif choice == '3':
            # 새 게임 GUI 모드
            engine = GameEngine()
            launch_gui_with_engine(engine)
        elif choice == '4':
            # 저장된 게임 로드 후 GUI 모드
            engine = GameEngine()
            launch_gui_with_engine(engine)
        elif choice == '5':
            handle_settings()
        elif choice == '6':
            print("\n게임을 종료합니다.")
            break
        else:
            print("잘못된 선택입니다. 1-6 사이의 숫자를 입력하세요.")

if __name__ == "__main__":
    main()