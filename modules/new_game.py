"""
새 게임 모듈
게임을 새로 시작할 때의 전체 플로우를 관리합니다.
"""

import os
import sys

# 부모 디렉토리를 sys.path에 추가하여 engine 임포트 가능하게 함
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import GameEngine
from modules.character_build import create_character
from modules.npc_dialogue import npc_meeting_sequence
from modules.time_manager import TimeManager, EnzymeSystem
from modules.ui_system import UISystem


def apply_character_to_stats(character_info):
    """캐릭터 정보를 게임 스탯에 반영합니다."""
    attrs = character_info.get('attributes', {})
    return {
        'strength': attrs.get('strength', 10),
        'agility': attrs.get('agility', 10),
        'intelligence': attrs.get('intelligence', 10),
        'perception': attrs.get('perception', 10),
        'endurance': attrs.get('endurance', 10),
        'charisma': attrs.get('charisma', 10),
        'neural_regen': attrs.get('neural_regen', 10)
    }


def initialize_new_game(character_info):
    """새 게임을 초기화하고 플레이어 데이터를 생성합니다."""
    engine = GameEngine()
    
    # 플레이어 정보 저장
    if 'player_info' not in engine.player_data:
        engine.player_data['player_info'] = {}
    engine.player_data['player_info']['name'] = character_info.get('name', 'Player')
    engine.player_data['player_info']['appearance'] = character_info.get('appearance', 'Default')
    
    # 능력치 업데이트
    final_attributes = apply_character_to_stats(character_info)
    attributes = engine.player_data.get('attributes', {})
    for attr, value in final_attributes.items():
        if attr in attributes and isinstance(attributes[attr], dict):
            attributes[attr]['value'] = value
    
    # 외모 정보 추가
    if 'appearance_data' not in engine.player_data:
        engine.player_data['appearance_data'] = {}
    engine.player_data['appearance_data']['appearance'] = character_info.get('appearance', 'Default')
    
    # 초기 상태 설정
    resources = engine.player_data.get('resources', {})
    if 'hp' in resources and isinstance(resources['hp'], dict):
        resources['hp']['current'] = resources['hp'].get('max', 100)
    if 'mental' in resources and isinstance(resources['mental'], dict):
        resources['mental']['current'] = resources['mental'].get('max', 100)
    if 'stamina' in resources and isinstance(resources['stamina'], dict):
        resources['stamina']['current'] = resources['stamina'].get('max', 50)
    
    # 초기 크레딧 설정
    wallet = engine.player_data.get('wallet', {})
    if isinstance(wallet, dict):
        wallet['credits'] = 500
    
    # 효소 시스템 초기화 (72시간 제공)
    if engine.enzyme_system:
        engine.enzyme_system.inject_enzyme(72)
    
    # 초기 아이템 추가
    if engine.player_inventory:
        engine.player_inventory.add_item('stimpack', 2)
        engine.player_inventory.add_item('repair_kit', 1)
    
    # 데이터 저장
    engine.save_game()
    
    return engine


def show_opening_sequence():
    """게임 오프닝 시퀀스를 표시합니다."""
    print("\n" + "="*60)
    print(" "*15 + "[ SF 일상 시뮬레이션 게임 ]")
    print("="*60)
    print("\n당신은 암흑 속에서 깨어난다.")
    print("시각이 돌아오고, 소리가 들리고, 감각이 돌아온다.")
    print("\n당신은 인공용병이다.")
    print("당신은 생체 공학의 산물이다.")
    print("당신은 지금 이 순간 새롭게 태어난 존재다.")
    print("\n당신의 몸 속에는 K-하이드롤레이즈 효소가 흐르고 있다.")
    print("그것이 없으면 당신은 72시간 내에 죽는다.")
    print("그것이 당신을 살아있게 한다.")
    print("그것이 당신을 노예로 만든다.")
    print("\n" + "="*60)
    
    input("\n[계속하려면 엔터를 누르세요...]")


def handle_new_game():
    """새 게임을 시작합니다."""
    try:
        # 오프닝 시퀀스
        show_opening_sequence()
        
        # 캐릭터 생성
        character_info = create_character()
        if character_info is None:
            print("\n게임 시작을 취소했습니다.")
            return
        
        # 게임 초기화
        print("\n게임을 초기화하고 있습니다...")
        engine = initialize_new_game(character_info)
        print("초기화 완료!\n")
        
        # NPC 대화 시퀀스
        try:
            npc_meeting_sequence()
        except Exception as e:
            print(f"NPC 시퀀스 실행 중 오류: {e}")
        
        # 게임이 시작되었습니다!
        print("게임이 시작되었습니다!")
        print(f"\n당신의 이름: {character_info.get('name', 'Unknown')}")
        print(f"당신의 외모: {character_info.get('appearance', 'Default')}")
        
        # 최종 능력치 표시
        attrs = character_info.get('attributes', {})
        print("\n최종 능력치:")
        print("-"*40)
        stat_names = {
            'strength': '힘 (STR)',
            'agility': '민첩 (AGI)',
            'intelligence': '지능 (INT)',
            'perception': '인지 (PER)',
            'endurance': '지구력 (END)',
            'charisma': '매력 (CHA)',
            'neural_regen': '신경재생 (NEU)'
        }
        for key, name in stat_names.items():
            value = attrs.get(key, 10)
            print(f"{name}: {value}")
        print("-"*40)
        
        # 초기 상태 표시
        print("\n" + "="*40)
        print("초기 상태 정보:")
        print("="*40)
        engine.show_status()
        
        # 효소 상태 표시
        if engine.enzyme_system:
            engine.enzyme_system.show_enzyme_status()
        
        # 게임 루프로 진입하기 전 대기
        input("게임 진입을 위해 엔터를 누르세요...")
        
        # 게임 메인 루프 시작
        main_game_loop(engine)
        
    except Exception as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()
        print("게임 시작을 중단합니다.")


def main_game_loop(engine):
    """게임의 메인 루프를 실행합니다."""
    try:
        ui = UISystem(engine)
    except Exception as e:
        print(f"UI 시스템 초기화 실패: {e}")
        return
    
    loop_counter = 0
    while True:
        try:
            loop_counter += 1
            if loop_counter > 1000:
                print("[경고] 게임 루프가 너무 오래 반복되었습니다. 메인 메뉴로 돌아갑니다.")
                break

            print(f"\n{'='*50}")
            print("[ 게임 메뉴 ]")
            print(f"{'='*50}")
            print("0. 메인 메뉴로 돌아가기")
            print("1. 이동 및 탐색")
            print("2. 세계 지도 보기")
            print("3. 상태 확인")
            print("4. 이동 기록")
            print("5. 저장 및 종료")
            print(f"{'='*50}")
            
            choice = input("선택: ").strip()
            
            if choice == '0':
                print("메인 메뉴로 돌아갑니다.")
                break
            elif choice == '1':
                ui.show_location_menu()
            
            elif choice == '2':
                ui.show_world_map()
            
            elif choice == '3':
                engine.show_status()
                if engine.enzyme_system:
                    engine.enzyme_system.show_enzyme_status()
            
            elif choice == '4':
                ui.show_travel_history()
            
            elif choice == '5':
                confirm = input("게임을 저장하고 종료하시겠습니까? (y/n): ").lower()
                if confirm in ['y', 'yes', '예']:
                    engine.save_game()
                    print("게임이 저장되었습니다.")
                    break
            
            else:
                print("[경고] 유효한 선택이 아닙니다. 0-5 사이의 숫자를 입력하세요.")
        
        except KeyboardInterrupt:
            print("\n\n게임을 중단합니다...")
            break
        except EOFError:
            print("\n\n게임을 종료합니다...")
            break
        except Exception as e:
            print(f"오류 발생: {e}")
            continue
