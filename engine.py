import json
import os
from modules.time_manager import TimeManager, EnzymeSystem
from modules.inventory import Inventory
from modules.travel_manager import TravelManager

class GameEngine:
    def __init__(self, save_path='data/stats.json', world_save_path='data/world_state.json'):
        self.save_path = save_path
        self.world_save_path = world_save_path
        self.player_data = self._load_stats()
        self.world_state = self._load_world_state()
        self.time_manager = TimeManager(self.world_state)
        self.enzyme_system = None  # _initialize_player_inventory에서 설정됨
        self.player_inventory = None
        self.travel_manager = TravelManager()
        self._initialize_player_inventory()

        # 2차 능력치 초기 계산
        self.recalculate_secondary_stats()

    def _load_stats(self):
        """JSON 파일에서 플레이어 데이터를 로드합니다."""
        if not os.path.exists(self.save_path):
            # 파일이 없으면 기본 데이터를 로드합니다 (data/stats.json)
            if os.path.exists('data/stats.json'):
                with open('data/stats.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                print(f"오류: {self.save_path} 파일을 찾을 수 없습니다.")
                return {}
        with open(self.save_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_world_state(self):
        """JSON 파일에서 세계 상태를 로드합니다."""
        if not os.path.exists(self.world_save_path):
            # 파일이 없으면 기본 데이터를 로드합니다 (data/world_state.json)
            if os.path.exists('data/world_state.json'):
                with open('data/world_state.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                print(f"오류: {self.world_save_path} 파일을 찾을 수 없습니다.")
                return {}
        with open(self.world_save_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _initialize_player_inventory(self):
        """플레이어 인벤토리를 초기화합니다."""
        inv_data = self.player_data.get('inventory', {
            'owner_id': 'player',
            'owner_name': '플레이어',
            'max_weight': 50.0,
            'items': {}
        })
        self.player_inventory = Inventory.from_dict(inv_data)
        
        # 효소 시스템 로드
        enzyme_data = self.player_data.get('enzyme_system', {
            'current_stability': 72 * 60,
            'max_stability': 72 * 60
        })
        self.enzyme_system = EnzymeSystem.from_dict(enzyme_data)

    def save_game(self):
        """현재 상태를 JSON 파일에 저장합니다."""
        # 시간과 효소 데이터 업데이트
        self.world_state['world']['time'] = self.time_manager.to_dict()
        
        # 플레이어 데이터에 효소 정보 추가
        if 'enzyme_system' not in self.player_data:
            self.player_data['enzyme_system'] = {}
        self.player_data['enzyme_system'] = self.enzyme_system.to_dict()
        
        # 플레이어 인벤토리 저장
        if 'inventory' not in self.player_data:
            self.player_data['inventory'] = {}
        self.player_data['inventory'] = self.player_inventory.to_dict()
        
        with open(self.save_path, 'w', encoding='utf-8') as f:
            json.dump(self.player_data, f, indent=2, ensure_ascii=False)
        
        with open(self.world_save_path, 'w', encoding='utf-8') as f:
            json.dump(self.world_state, f, indent=2, ensure_ascii=False)
        
        print("[시스템] 데이터가 성공적으로 저장되었습니다.")

    def load_game(self):
        """저장된 게임을 로드합니다."""
        try:
            self.player_data = self._load_stats()
            self.world_state = self._load_world_state()
            
            # 시간 매니저 재초기화
            self.time_manager = TimeManager(self.world_state)
            
            # 인벤토리 재초기화
            self._initialize_player_inventory()
            
            # 2차 능력치 재계산
            self.recalculate_secondary_stats()
            
            print("[시스템] 게임이 성공적으로 로드되었습니다.")
            return True
        except Exception as e:
            print(f"[시스템] 게임 로드 중 오류 발생: {e}")
            return False

    def get_stat(self, category, name):
        """특정 카테고리의 스탯 값을 가져옵니다."""
        try:
            return self.player_data[category][name]
        except KeyError:
            return None

    def recalculate_secondary_stats(self):
        """1차 능력치를 바탕으로 2차 능력치를 실시간 재계산합니다."""
        attr = self.player_data.get('attributes', {})

        strength = attr.get('strength', {}).get('value', 0) if isinstance(attr.get('strength', {}), dict) else 0
        perception = attr.get('perception', {}).get('value', 0) if isinstance(attr.get('perception', {}), dict) else 0
        endurance = attr.get('endurance', {}).get('value', 0) if isinstance(attr.get('endurance', {}), dict) else 0
        charisma = attr.get('charisma', {}).get('value', 0) if isinstance(attr.get('charisma', {}), dict) else 0
        intelligence = attr.get('intelligence', {}).get('value', 0) if isinstance(attr.get('intelligence', {}), dict) else 0
        agility = attr.get('agility', {}).get('value', 0) if isinstance(attr.get('agility', {}), dict) else 0
        neural = attr.get('neural_regen', {}).get('value', 0) if isinstance(attr.get('neural_regen', {}), dict) else 0

        second = self.player_data.setdefault('secondary_stats', {})

        second['max_hp'] = {'name': '최대 체력', 'value': int((endurance * 10) + (strength * 5))}
        second['max_stamina'] = {'name': '최대 기력', 'value': int((endurance * 8) + (agility * 4))}
        second['max_mental'] = {'name': '최대 정신력', 'value': int((intelligence * 7) + (neural * 7))}
        second['hp_regen'] = {'name': '체력 회복력', 'value': int((neural * 2) + endurance)}
        second['reaction_speed'] = {'name': '반응 속도', 'value': int((perception * 1.5) + agility)}
        second['attack_speed'] = {'name': '공격 속도', 'value': int((agility * 1.2) + (strength * 0.5))}
        second['run_speed'] = {'name': '달리기 속도', 'value': int((agility * 1.1) + (endurance * 0.3))}
        second['cyborg_capacity'] = {'name': '신체 개조 허용량', 'value': int((neural * 5) + (endurance * 2))}
        second['carry_capacity'] = {'name': '소지 중량 허용량', 'value': int((strength * 10) + (endurance * 5))}

        # 2차 스탯에 따라 주요 리소스 최대값 조정
        resources = self.player_data.get('resources', {})
        if 'hp' in resources and isinstance(resources['hp'], dict):
            resources['hp']['max'] = int(second['max_hp']['value'])
        if 'stamina' in resources and isinstance(resources['stamina'], dict):
            resources['stamina']['max'] = int(second['max_stamina']['value'])
        if 'mental' in resources and isinstance(resources['mental'], dict):
            resources['mental']['max'] = int(second['max_mental']['value'])

        # 현재 리소스는 새 max를 넘지 않도록 보정
        for key in ['hp', 'stamina', 'mental']:
            res = resources.get(key)
            if res and isinstance(res, dict):
                res['current'] = min(res.get('current', 0), res.get('max', 100))

        print('[시스템] 2차 능력치가 재계산되었습니다.')

    def update_primary_attribute(self, attr_name, delta):
        """1차 능력치 변경 시 2차 능력치 재계산을 자동 수행."""
        if attr_name not in self.player_data.get('attributes', {}):
            print(f"오류: {attr_name} 능력치를 찾을 수 없습니다.")
            return False

        current_value = self.player_data['attributes'][attr_name]['value']
        new_value = max(1, current_value + delta)
        self.player_data['attributes'][attr_name]['value'] = new_value

        print(f"[시스템] {self.player_data['attributes'][attr_name]['name']}이 {current_value} -> {new_value}로 변경되었습니다.")
        self.recalculate_secondary_stats()
        return True

    def get_current_location(self):
        return self.world_state.get('world', {}).get('current_location')

    def add_dna_learning_data(self, amount):
        if amount <= 0:
            print('오류: DNA 학습 데이터 양은 양수여야 합니다.')
            return

        # 기존 데이터 유지, 새로 초기화하지 않음
        if 'dna_learning' not in self.player_data:
            self.player_data['dna_learning'] = {'current': 0, 'threshold': 100, 'ready_to_evolve': False}
        
        dna = self.player_data['dna_learning']
        if not isinstance(dna, dict):
            dna = self.player_data['dna_learning'] = {'current': 0, 'threshold': 100, 'ready_to_evolve': False}
        
        dna['current'] = dna.get('current', 0) + amount

        print(f"[시스템] DNA 학습 데이터를 +{amount} 획득했습니다. (현재 {dna['current']} / {dna.get('threshold', 100)})")

        if dna['current'] >= dna.get('threshold', 100):
            dna['ready_to_evolve'] = True
            print('[알림] 진화 준비 상태가 되었습니다. 용병 사무소에서 레벨업을 진행하세요.')

    def can_level_up(self):
        dna = self.player_data.get('dna_learning', {})
        location = self.get_current_location()
        if not dna or not isinstance(dna, dict):
            return False
        if not dna.get('ready_to_evolve', False):
            return False
        if location != 'mercenary_office':
            return False
        return True

    def level_up(self, attribute_name):
        if not self.can_level_up():
            if self.get_current_location() != 'mercenary_office':
                print('[경고] 레벨업은 용병 사무소에서만 가능합니다.')
            else:
                print('[경고] DNA 학습 데이터가 충분히 쌓이지 않았습니다.')
            return False

        attr_name = attribute_name.lower()
        if attr_name not in self.player_data.get('attributes', {}):
            print(f"오류: 유효하지 않은 능력치 '{attribute_name}' 입니다.")
            return False

        self.player_data['attributes'][attr_name]['value'] += 1
        dna = self.player_data['dna_learning']
        dna['current'] -= dna['threshold']
        dna['ready_to_evolve'] = dna['current'] >= dna['threshold']

        print(f"[성공] '{self.player_data['attributes'][attr_name]['name']}'이(가) +1 상승했습니다.")
        self.recalculate_secondary_stats()
        return True

    def update_resource(self, name, amount):
        """HP, 정신력 같은 리소스 수치를 변경합니다. (Max값 제한 포함)"""
        resources = self.player_data.get('resources', {})
        res = resources.get(name) if isinstance(resources, dict) else None
        
        if res and isinstance(res, dict):
            current = res.get('current', 0)
            max_val = res.get('max', 100)
            res['current'] = max(0, min(max_val, current + amount))
            print(f"[알림] {res.get('name', name)} 변동: {amount} (현재: {res['current']}/{max_val})")
            
            # 위험 상태 체크
            if res['current'] <= 0:
                print(f"!!! 경고: {res.get('name', name)}이 바닥났습니다. 치명적인 상태입니다. !!!")
        else:
            print(f"오류: {name}이라는 리소스를 찾을 수 없습니다.")

    def show_status(self):
        """현재 플레이어의 전체 상태를 깔끔하게 출력합니다."""
        print("\n" + "="*30)
        print("   [ PLAYER STATUS REPORT ]")
        print("="*30)
        for k, v in self.player_data['resources'].items():
            print(f"{v['name']}: {v['current']}/{v['max']}")
        print("-"*30)
        for k, v in self.player_data['attributes'].items():
            print(f"{v['name']}: {v['value']}")
        print("-"*30)
        if 'secondary_stats' in self.player_data:
            for k, v in self.player_data['secondary_stats'].items():
                print(f"{v['name']}: {v['value']}")
            print("-"*30)
        print(f"보유 크레딧: {self.player_data['wallet']['credits']} cr")
        print("="*30 + "\n")

    def travel_to(self, destination):
        """장소로 이동합니다."""
        return self.travel_manager.travel(self, destination)
    
    def get_available_destinations(self):
        """현재 위치에서 갈 수 있는 목적지 목록을 반환합니다."""
        return self.travel_manager.get_available_destinations(self.get_current_location())
    
    def get_location_info(self, location_id=None):
        """장소 정보를 반환합니다."""
        if location_id is None:
            location_id = self.get_current_location()
        return self.travel_manager.get_location_info(location_id)

# 테스트용 코드
if __name__ == "__main__":
    engine = GameEngine()
    engine.show_status()