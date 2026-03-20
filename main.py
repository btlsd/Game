from modules.menu import show_main_menu, get_menu_choice
from modules.new_game import handle_new_game
from modules.load_game import handle_load_game
from modules.settings import handle_settings

def main():
    while True:
        show_main_menu()
        choice = get_menu_choice()

        if choice == '1':
            handle_new_game()
        elif choice == '2':
            handle_load_game()
        elif choice == '3':
            handle_settings()
        elif choice == '4':
            print("\n게임을 종료합니다.")
            break
        else:
            print("잘못된 선택입니다. 1-4 사이의 숫자를 입력하세요.")

if __name__ == "__main__":
    main()