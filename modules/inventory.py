"""
인벤토리 모듈
플레이어와 NPC의 소지품을 관리합니다.
"""

import json
import os


class Inventory:
    """인벤토리를 관리하는 클래스"""
    
    def __init__(self, owner_id, owner_name, max_weight=50.0, items_data_file='data/items.json'):
        self.owner_id = owner_id
        self.owner_name = owner_name
        self.max_weight = max_weight
        self.items = {}  # {item_id: count}
        self.items_data = self._load_items_data(items_data_file)
    
    def _load_items_data(self, file_path):
        """아이템 데이터를 로드합니다."""
        if not os.path.exists(file_path):
            print(f"오류: {file_path}를 찾을 수 없습니다.")
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('items', {})
        except json.JSONDecodeError:
            print(f"오류: {file_path} 파싱 실패")
            return {}
    
    def add_item(self, item_id, quantity=1):
        """아이템을 인벤토리에 추가합니다."""
        if item_id not in self.items_data:
            print(f"오류: '{item_id}' 아이템을 찾을 수 없습니다.")
            return False
        
        # 무게 체크
        item_weight = self.items_data[item_id]['weight'] * quantity
        if self.get_total_weight() + item_weight > self.max_weight:
            print(f"오류: 무게 제한을 초과합니다. (현재: {self.get_total_weight():.1f}/{self.max_weight})")
            return False
        
        if item_id not in self.items:
            self.items[item_id] = 0
        
        self.items[item_id] += quantity
        return True
    
    def remove_item(self, item_id, quantity=1):
        """아이템을 인벤토리에서 제거합니다."""
        if item_id not in self.items or self.items[item_id] < quantity:
            print(f"오류: '{item_id}' 아이템이 부족합니다.")
            return False
        
        self.items[item_id] -= quantity
        if self.items[item_id] <= 0:
            del self.items[item_id]
        
        return True
    
    def get_item_count(self, item_id):
        """특정 아이템의 개수를 반환합니다."""
        return self.items.get(item_id, 0)
    
    def has_item(self, item_id, quantity=1):
        """특정 아이템을 충분히 소유하고 있는지 확인합니다."""
        return self.get_item_count(item_id) >= quantity
    
    def get_total_weight(self):
        """인벤토리의 총 무게를 반환합니다."""
        total = 0
        for item_id, count in self.items.items():
            if item_id in self.items_data:
                total += self.items_data[item_id]['weight'] * count
        return total
    
    def get_total_value(self):
        """인벤토리의 총 가치를 반환합니다."""
        total = 0
        for item_id, count in self.items.items():
            if item_id in self.items_data:
                total += self.items_data[item_id].get('value', 0) * count
        return total
    
    def show_inventory(self, verbose=True):
        """인벤토리를 표시합니다."""
        if verbose:
            print(f"\n{'='*50}")
            print(f"[ {self.owner_name}의 인벤토리 ]")
            print(f"{'='*50}")
        
        if not self.items:
            print("비어있습니다.")
            if verbose:
                print(f"{'='*50}\n")
            return
        
        for i, (item_id, count) in enumerate(self.items.items(), 1):
            item_data = self.items_data.get(item_id, {})
            item_name = item_data.get('name', item_id)
            item_value = item_data.get('value', 0)
            
            if verbose:
                print(f"{i}. {item_name} x{count} ({item_value * count}cr)")
            else:
                print(f"{item_name} x{count}", end=" | ")
        
        if verbose:
            print("-" * 50)
            print(f"무게: {self.get_total_weight():.1f}/{self.max_weight}")
            print(f"총 가치: {self.get_total_value()}cr")
            print("="*50 + "\n")
        else:
            print()
    
    def to_dict(self):
        """인벤토리를 딕셔너리로 변환합니다 (저장용)."""
        return {
            'owner_id': self.owner_id,
            'owner_name': self.owner_name,
            'max_weight': self.max_weight,
            'items': self.items
        }
    
    @staticmethod
    def from_dict(data, items_data_file='data/items.json'):
        """딕셔너리로부터 인벤토리를 생성합니다 (로드용)."""
        inv = Inventory(
            data['owner_id'],
            data['owner_name'],
            data.get('max_weight', 50.0),
            items_data_file
        )
        inv.items = data.get('items', {})
        return inv
    
    def transfer_item(self, target_inventory, item_id, quantity=1):
        """다른 인벤토리로 아이템을 이전합니다."""
        if not self.has_item(item_id, quantity):
            print(f"오류: 이전할 '{item_id}' 아이템이 부족합니다.")
            return False
        
        if not target_inventory.add_item(item_id, quantity):
            return False
        
        self.remove_item(item_id, quantity)
        return True
