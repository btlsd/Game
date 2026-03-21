#!/usr/bin/env python
# -*- coding: utf-8 -*-

from modules.gui_manager import LaunchingMenuGUI, GameGUI


def show_launching_menu():
    """런칭 메뉴 표시"""
    while True:
        menu = LaunchingMenuGUI()
        action = menu.run()
        
        if action == "new_game":
            # 새 게임 시작
            game = GameGUI(is_new_game=True)
            game.start_game()
        
        elif action == "load_game":
            # 게임 불러오기
            game = GameGUI(is_new_game=False)
            game.start_game()
        
        elif action == "settings":
            # 설정 (현재는 미구현)
            pass
        
        elif action == "exit":
            # 게임 종료
            break


def main():
    """메인 함수"""
    show_launching_menu()


if __name__ == "__main__":
    main()
