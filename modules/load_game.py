"""
게임 불러오기 모듈
저장된 게임 데이터를 불러오는 기능을 처리합니다.
"""

import os
import sys

# 부모 디렉토리를 sys.path에 추가하여 engine 임포트 가능하게 함
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import GameEngine

def handle_load_game():
    """저장된 게임을 불러옵니다."""
    if os.path.exists('data/stats.json'):
        print("\n저장된 게임을 불러옵니다...")
        game = GameEngine()
        game.show_status()
        # 여기서 게임 루프를 시작할 수 있습니다.
        run_game_loop(game)
    else:
        print("\n저장된 게임 데이터가 없습니다. 새 게임을 시작하세요.")

def run_game_loop(game):
    """게임 루프를 실행합니다."""
    print("\n게임 루프 시작 (테스트용)")
    # 예시: 해킹 시도 중 뇌 과부하 발생 (정신력 -20)
    print(">> 시스템 해킹을 시도합니다... (실패!)")
    game.update_resource('mental', -20)

    # 예시: 에너지 드링크 섭취 (기력 +10)
    print(">> '네오-콜라'를 마십니다.")
    game.update_resource('stamina', 10)

    game.show_status()
    # 실제 게임 루프에서는 사용자 입력을 받아 처리
    input("계속하려면 Enter를 누르세요...")