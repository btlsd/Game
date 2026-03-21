#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""SF 일상 시뮬레이션 게임 런처"""

from modules.gui_manager import LaunchingMenuGUI, GameGUI


def main():
    """메인 함수 - 런칭 메뉴를 표시하고 사용자 선택에 따라 게임을 시작합니다"""
    while True:
        # 런칭 메뉴 표시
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


if __name__ == "__main__":
    main()