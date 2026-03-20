"""
NPC 대화 모듈 (데이터 기반)
JSON 파일에서 대화 데이터를 로드하여 NPC와의 상호작용을 관리합니다.
대화는 이벤트를 트리거할 수 있고, 이벤트는 대화를 호출할 수 있습니다.
"""

import json
import os


class DialogueSystem:
    """대화 시스템을 관리하는 클래스"""
    
    def __init__(self, dialogue_file='data/dialogues.json', event_file='data/events_data.json'):
        self.dialogue_file = dialogue_file
        self.event_file = event_file
        self.dialogues = self._load_dialogues()
        self.events = self._load_events()
        self.game_state = {}  # 게임 상태 플래그 저장
    
    def _load_dialogues(self):
        """대화 데이터를 로드합니다."""
        if not os.path.exists(self.dialogue_file):
            print(f"오류: {self.dialogue_file}을 찾을 수 없습니다.")
            return {}
        
        try:
            with open(self.dialogue_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('dialogues', {})
        except json.JSONDecodeError:
            print(f"오류: {self.dialogue_file} 파싱 실패")
            return {}
    
    def _load_events(self):
        """이벤트 데이터를 로드합니다."""
        if not os.path.exists(self.event_file):
            print(f"오류: {self.event_file}을 찾을 수 없습니다.")
            return {}
        
        try:
            with open(self.event_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('events', {})
        except json.JSONDecodeError:
            print(f"오류: {self.event_file} 파싱 실패")
            return {}
    
    def show_dialogue_choice(self, choices):
        """플레이어에게 대화 선택지를 제시합니다."""
        print("\n" + "-"*50)
        for i, choice in enumerate(choices, 1):
            print(f"{i}. {choice['text']}")
        print("-"*50)
        
        while True:
            try:
                choice_input = input("선택: ").strip()
                if choice_input.isdigit() and 1 <= int(choice_input) <= len(choices):
                    return int(choice_input) - 1
                else:
                    print(f"1-{len(choices)} 중 선택하세요.")
            except KeyboardInterrupt:
                return 0
    
    def play_dialogue(self, dialogue_id):
        """특정 ID의 대화를 재생합니다.
        
        Returns:
            str or None: 선택된 태도 (attitude) 또는 None
        """
        if dialogue_id not in self.dialogues:
            print(f"오류: 대화 '{dialogue_id}'을 찾을 수 없습니다.")
            return None
        
        dialogue = self.dialogues[dialogue_id]
        selected_attitude = None
        
        print("\n" + "="*50)
        print(f"     [ {dialogue['npc']} ]")
        print("="*50)
        
        for line in dialogue.get('lines', []):
            speaker = line.get('speaker', dialogue.get('npc'))
            text = line.get('text', '')
            
            print(f"\n[{speaker}]")
            print(text)
            
            # 선택지가 있으면 처리
            if 'choices' in line:
                choice_index = self.show_dialogue_choice(line['choices'])
                chosen_option = line['choices'][choice_index]
                
                # 태도 설정
                if 'attitude_set' in chosen_option:
                    selected_attitude = chosen_option['attitude_set']
                
                # 다음 대화 호출
                next_dialogue = chosen_option.get('next_dialogue')
                if next_dialogue:
                    # 재귀 호출에서 반환된 태도를 우선함
                    next_attitude = self.play_dialogue(next_dialogue)
                    if next_attitude is not None:
                        selected_attitude = next_attitude
                
                # 선택지 선택 시 이벤트
                event_id = chosen_option.get('event_on_select')
                if event_id:
                    self.execute_event(event_id)
            else:
                # 일반 대사는 엔터 대기
                if line.get('pause', True):
                    input("\n[계속하려면 엔터를 누르세요]")
            
            # 대사 완료 후 이벤트 실행
            event_id = line.get('event_on_complete')
            if event_id:
                self.execute_event(event_id)
        
        return selected_attitude
    
    def execute_event(self, event_id):
        """이벤트를 실행합니다."""
        if event_id not in self.events:
            print(f"오류: 이벤트 '{event_id}'을 찾을 수 없습니다.")
            return
        
        event = self.events[event_id]
        
        for action in event.get('actions', []):
            action_type = action.get('type')
            
            if action_type == 'log':
                print(f"\n{action.get('message', '')}")
            
            elif action_type == 'dialogue':
                dialogue_id = action.get('dialogue_id')
                if dialogue_id:
                    self.play_dialogue(dialogue_id)
            
            elif action_type == 'flag_set':
                flag_name = action.get('flag_name')
                flag_value = action.get('value')
                if flag_name:
                    self.game_state[flag_name] = flag_value
            
            elif action_type == 'pause':
                input("\n[계속하려면 엔터를 누르세요]")
        
        # 다음 이벤트 실행
        next_event = event.get('next_event')
        if next_event:
            self.execute_event(next_event)


def npc_meeting_sequence():
    """NPC 만남의 전체 시퀀스"""
    system = DialogueSystem()
    
    # 첫 번째 소개 대화
    system.play_dialogue('mercenary_office_intro')
    input("\n[계속하려면 엔터를 누르세요]")
    
    # 첫 번째 만남 (선택지 포함) - 이제 항상 attitude 반환
    attitude = system.play_dialogue('first_meeting')
    if attitude is None:
        attitude = 'professional'  # 기본값
    
    input("\n[계속하려면 엔터를 누르세요]")
    
    # 태도에 따른 두 번째 만남
    second_dialogue_map = {
        'professional': 'second_meeting_professional',
        'understanding': 'second_meeting_understanding',
        'direct': 'second_meeting_direct',
        'respect': 'second_meeting_respect'
    }
    
    second_dialogue = second_dialogue_map.get(attitude, 'second_meeting_professional')
    system.play_dialogue(second_dialogue)
