"""
세계 상태 관리자
게임 세계의 모든 상태를 관리합니다 (NPC, 위치, 퀘스트, 아이템 등).
"""

import json
import os
from modules.inventory import Inventory


class WorldManager:
    """게임 세계의 모든 상태를 관리하는 클래스"""
    
    def __init__(self, world_state_file='data/world_state.json', items_file='data/items.json'):
        self.world_state_file = world_state_file
        self.items_file = items_file
        self.state = self._load_world_state()
        self.npcs_inventory = {}  # NPC 인벤토리 캐시
        self._load_npc_inventories()
    
    def _load_world_state(self):
        """세계 상태를 로드합니다."""
        if not os.path.exists(self.world_state_file):
            print(f"오류: {self.world_state_file}을 찾을 수 없습니다.")
            return {}
        
        try:
            with open(self.world_state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"오류: {self.world_state_file} 파싱 실패")
            return {}
    
    def _load_npc_inventories(self):
        """모든 NPC의 인벤토리를 로드합니다."""
        for npc_id, npc_data in self.state.get('npcs', {}).items():
            inv_data = npc_data.get('inventory', {})
            self.npcs_inventory[npc_id] = Inventory.from_dict(inv_data, self.items_file)
    
    def save_world_state(self):
        """세계 상태를 파일에 저장합니다."""
        # NPC 인벤토리 업데이트
        for npc_id, inventory in self.npcs_inventory.items():
            if npc_id in self.state['npcs']:
                self.state['npcs'][npc_id]['inventory'] = inventory.to_dict()
        
        try:
            with open(self.world_state_file, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2, ensure_ascii=False)
            print("[시스템] 세계 상태가 저장되었습니다.")
        except IOError as e:
            print(f"오류: 세계 상태 저장 실패 - {e}")
    
    def get_npc_by_id(self, npc_id):
        """ID로 NPC 데이터를 조회합니다."""
        return self.state['npcs'].get(npc_id, None)
    
    def get_npc_by_name(self, name):
        """이름으로 NPC 데이터를 조회합니다."""
        for npc_id, npc_data in self.state.get('npcs', {}).items():
            if npc_data['name'] == name:
                return npc_id, npc_data
        return None, None
    
    def get_npc_inventory(self, npc_id):
        """NPC의 인벤토리를 반환합니다."""
        return self.npcs_inventory.get(npc_id, None)
    
    def get_location(self, location_id):
        """위치 데이터를 조회합니다."""
        return self.state['locations'].get(location_id, None)
    
    def get_current_location(self):
        """현재 위치를 조회합니다."""
        location_id = self.state['world'].get('current_location')
        return self.get_location(location_id)
    
    def move_to_location(self, location_id):
        """위치를 이동합니다."""
        if location_id not in self.state['locations']:
            print(f"오류: 위치 '{location_id}'을 찾을 수 없습니다.")
            return False
        
        current_location = self.state['world'].get('current_location')
        current_data = self.get_location(current_location)
        
        # 현재 위치에서 이동 가능한지 확인
        if location_id not in current_data.get('exits', []):
            print(f"오류: '{location_id}'로 이동할 수 없습니다.")
            return False
        
        self.state['world']['current_location'] = location_id
        location = self.get_location(location_id)
        print(f"\n[ {location['name']} ]로 이동했습니다.")
        print(f"{location['description']}")
        return True
    
    def get_npcs_in_location(self, location_id):
        """특정 위치의 모든 NPC를 반환합니다."""
        location = self.get_location(location_id)
        if not location:
            return []
        
        npc_ids = location.get('npcs', [])
        npcs = []
        for npc_id in npc_ids:
            npc_data = self.get_npc_by_id(npc_id)
            if npc_data:
                npcs.append((npc_id, npc_data))
        
        return npcs
    
    def update_npc_status(self, npc_id, status):
        """NPC의 상태를 업데이트합니다."""
        if npc_id in self.state['npcs']:
            self.state['npcs'][npc_id]['status'] = status
    
    def update_npc_relationship(self, npc_id, change):
        """NPC와의 관계도를 변경합니다."""
        if npc_id in self.state['npcs']:
            self.state['npcs'][npc_id]['relationship'] += change
    
    def get_quest(self, quest_id):
        """퀘스트 데이터를 조회합니다."""
        return self.state['quests'].get(quest_id, None)
    
    def update_quest_status(self, quest_id, status):
        """퀘스트 상태를 변경합니다."""
        if quest_id in self.state['quests']:
            self.state['quests'][quest_id]['status'] = status
    
    def get_world_info(self):
        """세계 정보를 반환합니다."""
        return self.state['world']
    
    def get_all_npcs(self):
        """모든 NPC를 반환합니다."""
        return self.state.get('npcs', {})
    
    def show_current_location(self):
        """현재 위치 정보를 표시합니다."""
        location = self.get_current_location()
        if location:
            print(f"\n[ {location['name']} ]")
            print(location['description'])
            
            # 현재 위치의 NPC 표시
            npcs = self.get_npcs_in_location(location['id'])
            if npcs:
                print("\n이곳에 있는 사람들:")
                for npc_id, npc_data in npcs:
                    print(f"  - {npc_data['name']}")
