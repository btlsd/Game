"""
소매치기/훔치기 모듈
플레이어가 NPC나 환경에서 물건을 훔칠 수 있습니다.
성공 확률은 플레이어의 능력치와 NPC의 경계도에 따라 결정됩니다.
"""

import random
from modules.inventory import Inventory


class TheftSystem:
    """소매치기/훔치기 시스템"""
    
    def __init__(self, player_attributes, player_inventory, npc_inventory=None):
        self.player_attr = player_attributes  # {agility, perception, ...}
        self.player_inv = player_inventory
        self.npc_inv = npc_inventory
        self.player_mental = 100  # 신경 안정도 (발각 시 감소)
    
    def calculate_steal_success(self, item_value):
        """아이템 훔치기 성공 확률을 계산합니다.
        
        요소:
        - 플레이어 민첩성 (높을수록 성공률 높음)
        - 아이템 가치 (비싼 아이템일수록 성공률 낮음)
        - 기본 성공률: 50%
        """
        agility = self.player_attr.get('agility', 10)
        perception = self.player_attr.get('perception', 10)
        
        base_success = 50
        agility_bonus = (agility - 10) * 3  # 민첩성이 높을수록 보너스
        perception_bonus = (perception - 10) * 2  # 인지도 약간 도움
        value_penalty = min(item_value / 20, 30)  # 가치가 높을수록 페널티
        
        success_rate = base_success + agility_bonus + perception_bonus - value_penalty
        return max(5, min(95, success_rate))  # 5~95% 범위로 클램핑
    
    def show_stealable_items(self):
        """훔칠 수 있는 아이템 목록을 표시합니다."""
        if not self.npc_inv or not self.npc_inv.items:
            print("\n훔칠 물건이 없습니다.")
            return []
        
        print("\n" + "-"*50)
        print(f"[ {self.npc_inv.owner_name}의 소지품 ]")
        print("-"*50)
        
        stealable_items = []
        for item_id, count in self.npc_inv.items.items():
            item_data = self.npc_inv.items_data.get(item_id, {})
            item_name = item_data.get('name', item_id)
            item_value = item_data.get('value', 0)
            
            success_rate = self.calculate_steal_success(item_value)
            print(f"  - {item_name} x{count}")
            print(f"    가치: {item_value}cr | 성공률: {success_rate:.0f}%")
            
            stealable_items.append((item_id, count, item_value, success_rate))
        
        print("-"*50)
        return stealable_items
    
    def attempt_steal(self, item_id, quantity=1):
        """아이템 훔치기를 시도합니다."""
        if not self.npc_inv:
            print("오류: 대상이 지정되지 않았습니다.")
            return False
        
        if not self.npc_inv.has_item(item_id, quantity):
            print(f"오류: 해당 아이템을 충분히 찾을 수 없습니다.")
            return False
        
        item_data = self.npc_inv.items_data.get(item_id, {})
        item_name = item_data.get('name', item_id)
        item_value = item_data.get('value', 0)
        
        success_rate = self.calculate_steal_success(item_value)
        
        print(f"\n[ {item_name} x{quantity}를 훔치려고 시도합니다 ]")
        print(f"성공률: {success_rate:.0f}%")
        input("[엔터를 눌러 시도...]")
        
        roll = random.random() * 100
        
        if roll < success_rate:
            # 성공
            if self.npc_inv.transfer_item(self.player_inv, item_id, quantity):
                print(f"\n✓ 성공! {item_name} x{quantity}를 훔쳤습니다!")
                return True
            else:
                print(f"\n오류: 인벤토리가 가득 찼습니다.")
                return False
        else:
            # 실패
            print(f"\n✗ 실패! {self.npc_inv.owner_name}이 당신을 발각했습니다!")
            print(f"\n[{self.npc_inv.owner_name}]")
            print(f"뭐 하는 짓이야! 도둑놈!")
            
            # 신경 안정도 감소
            self.player_mental = max(0, self.player_mental - 20)
            print(f"\n신경이 불안정해졌습니다. (신경 안정도: -{20})")
            
            return False
    
    def initiate_theft(self):
        """소매치기 메뉴를 시작합니다."""
        if not self.npc_inv:
            print("오류: 대상 NPC가 없습니다.")
            return False
        
        print(f"\n[ {self.npc_inv.owner_name}의 물건을 훔치려고 합니다 ]")
        print("주의: 발각되면 신경 안정도가 감소합니다!")
        
        items = self.show_stealable_items()
        
        if not items:
            return False
        
        print("\n훔칠 물품을 선택하세요 (숫자 입력, 0 = 취소):")
        for i, (item_id, count, value, rate) in enumerate(items, 1):
            item_name = self.npc_inv.items_data.get(item_id, {}).get('name', item_id)
            print(f"{i}. {item_name}")
        
        choice = input("선택: ").strip()
        
        if choice == '0':
            print("훔치는 것을 포기했습니다.")
            return False
        
        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(items):
                item_id, count, value, rate = items[choice_idx]
                
                quantity = input(f"몇 개를 훔칠 것입니까? (최대 {count}): ").strip()
                
                try:
                    qty = int(quantity)
                    if 1 <= qty <= count:
                        return self.attempt_steal(item_id, qty)
                    else:
                        print(f"오류: 1-{count} 범위의 숫자를 입력하세요.")
                except ValueError:
                    print("오류: 숫자를 입력하세요.")
        except (ValueError, IndexError):
            print("오류: 유효한 선택을 입력하세요.")
        
        return False


def initiate_theft_from_npc(player_attributes, player_inventory, npc_inventory):
    """NPC에게서 물건을 훔치려는 시도를 시작합니다."""
    theft = TheftSystem(player_attributes, player_inventory, npc_inventory)
    return theft.initiate_theft()
