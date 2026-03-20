import random
import json
import sys
import os
from typing import Dict, List, Any, Optional

# 부모 디렉토리를 sys.path에 추가하여 engine 임포트 가능하게 함
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import GameEngine

class EventModule:
    """SF적인 일상 사건을 랜덤으로 발생시키는 이벤트 모듈"""

    def __init__(self, engine: GameEngine, events_path: str = 'data/events.json'):
        self.engine = engine
        self.events_path = events_path
        self.events = self._load_events()

    def _load_events(self) -> Dict[str, Any]:
        """이벤트 데이터를 JSON 파일에서 로드합니다."""
        try:
            with open(self.events_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"경고: {self.events_path} 파일을 찾을 수 없습니다. 기본 이벤트로 시작합니다.")
            return self._get_default_events()

    def _get_default_events(self) -> Dict[str, Any]:
        """기본 SF 이벤트 목록을 반환합니다."""
        return {
            "events": [
                {
                    "name": "지하철 지연",
                    "description": "네트워크 해킹으로 인해 지하철이 30분 지연됩니다.",
                    "effects": [
                        {"type": "resource", "name": "Stress", "amount": 10},
                        {"type": "resource", "name": "HP", "amount": -5}
                    ],
                    "choices": [
                        {"text": "인내하며 기다린다", "effects": []},
                        {"text": "해킹을 시도한다", "effects": [{"type": "skill", "name": "Hacking", "amount": 1}], "requirements": {"Hacking": 15}}
                    ]
                },
                {
                    "name": "사이버 테러 발생",
                    "description": "도시 네트워크에 바이러스가 퍼져 혼란이 발생합니다.",
                    "effects": [
                        {"type": "resource", "name": "Stress", "amount": 15},
                        {"type": "currency", "name": "Credits", "amount": -50}
                    ],
                    "choices": [
                        {"text": "안전한 곳으로 피한다", "effects": []},
                        {"text": "바이러스를 분석한다", "effects": [{"type": "skill", "name": "Hacking", "amount": 2}], "requirements": {"Hacking": 20}}
                    ]
                },
                {
                    "name": "AI 어시스턴트 고장",
                    "description": "개인 AI 어시스턴트가 갑자기 오작동을 일으킵니다.",
                    "effects": [
                        {"type": "resource", "name": "Stress", "amount": 8}
                    ],
                    "choices": [
                        {"text": "수동으로 재부팅한다", "effects": []},
                        {"text": "해킹으로 고친다", "effects": [{"type": "skill", "name": "Hacking", "amount": 1}], "requirements": {"Hacking": 10}}
                    ]
                },
                {
                    "name": "데이터 유출 경고",
                    "description": "개인 데이터가 유출될 위기에 처했습니다.",
                    "effects": [
                        {"type": "resource", "name": "Stress", "amount": 12}
                    ],
                    "choices": [
                        {"text": "보안 시스템을 강화한다", "effects": [{"type": "skill", "name": "Hacking", "amount": 1}]},
                        {"text": "무시한다", "effects": [{"type": "resource", "name": "Stress", "amount": 5}]}
                    ]
                },
                {
                    "name": "네트워크 다운",
                    "description": "지역 네트워크가 일시적으로 다운되었습니다.",
                    "effects": [
                        {"type": "resource", "name": "Stress", "amount": 6}
                    ],
                    "choices": [
                        {"text": "기다린다", "effects": []},
                        {"text": "임시 네트워크를 구축한다", "effects": [{"type": "skill", "name": "Hacking", "amount": 1}], "requirements": {"Hacking": 12}}
                    ]
                },
                {
                    "name": "드론 배달 사고",
                    "description": "드론 배달 중 사고가 발생해 물건이 파손되었습니다.",
                    "effects": [
                        {"type": "currency", "name": "Credits", "amount": -30}
                    ],
                    "choices": [
                        {"text": "배상을 요구한다", "effects": [{"type": "currency", "name": "Credits", "amount": 20}]},
                        {"text": "포기한다", "effects": []}
                    ]
                }
            ]
        }

    def trigger_random_event(self) -> Optional[Dict[str, Any]]:
        """랜덤으로 이벤트를 발생시키고 결과를 반환합니다."""
        if not self.events.get('events'):
            print("[시스템] 사용할 수 있는 이벤트가 없습니다.")
            return None

        event = random.choice(self.events['events'])
        print(f"\n🚨 [이벤트 발생] {event['name']}")
        print(f"📝 {event['description']}")

        # 기본 효과 적용
        self._apply_effects(event.get('effects', []))

        # 선택지 제시 (있는 경우)
        if 'choices' in event and event['choices']:
            self._present_choices(event['choices'])

        return event

    def _apply_effects(self, effects: List[Dict[str, Any]]) -> None:
        """이벤트 효과를 적용합니다."""
        for effect in effects:
            effect_type = effect.get('type')
            name = effect.get('name')
            amount = effect.get('amount', 0)

            if effect_type == 'resource':
                self.engine.update_resource(name, amount)
            elif effect_type == 'skill':
                # 스킬 증가 (간단한 구현)
                current_skill = self.engine.get_stat('skills', name) or 0
                new_skill = current_skill + amount
                self.engine.player_data['skills'][name] = new_skill
                print(f"[알림] {name} 스킬이 {amount}만큼 증가했습니다. (현재: {new_skill})")
            elif effect_type == 'currency':
                current_credits = self.engine.get_stat('currency', name) or 0
                new_credits = current_credits + amount
                self.engine.player_data['currency'][name] = new_credits
                print(f"[알림] {name}이 {amount}만큼 변동했습니다. (현재: {new_credits})")

    def _present_choices(self, choices: List[Dict[str, Any]]) -> None:
        """플레이어에게 선택지를 제시합니다."""
        print("\n선택지:")
        for i, choice in enumerate(choices, 1):
            req_text = ""
            if 'requirements' in choice:
                req = choice['requirements']
                skill_name = list(req.keys())[0]
                skill_value = req[skill_name]
                current_skill = self.engine.get_stat('skills', skill_name) or 0
                if current_skill < skill_value:
                    req_text = f" (요구 스킬: {skill_name} {skill_value}, 현재: {current_skill})"
            print(f"{i}. {choice['text']}{req_text}")

        # 간단한 선택 처리 (실제 게임에서는 사용자 입력을 받아야 함)
        # 여기서는 랜덤 선택으로 시뮬레이션
        available_choices = [c for c in choices if self._check_requirements(c.get('requirements', {}))]
        if available_choices:
            chosen = random.choice(available_choices)
            print(f"\n➡️ 선택: {chosen['text']}")
            self._apply_effects(chosen.get('effects', []))
        else:
            print("\n❌ 선택 가능한 선택지가 없습니다.")

    def _check_requirements(self, requirements: Dict[str, int]) -> bool:
        """선택지 요구사항을 확인합니다."""
        for skill_name, required_value in requirements.items():
            current_value = self.engine.get_stat('skills', skill_name) or 0
            if current_value < required_value:
                return False
        return True

    def save_events(self) -> None:
        """이벤트 데이터를 파일에 저장합니다."""
        with open(self.events_path, 'w', encoding='utf-8') as f:
            json.dump(self.events, f, indent=2, ensure_ascii=False)
        print("[시스템] 이벤트 데이터가 저장되었습니다.")