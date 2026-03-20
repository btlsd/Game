"""
거래 모듈
플레이어와 NPC 간의 아이템 거래를 처리합니다.
"""

from modules.inventory import Inventory


class Trade:
    """거래를 관리하는 클래스"""
    
    def __init__(self, player_inventory, npc_inventory, player_credits, npc_credits):
        self.player_inv = player_inventory
        self.npc_inv = npc_inventory
        self.player_credits = player_credits
        self.npc_credits = npc_credits
        self.player_items_offered = {}  # {item_id: quantity}
        self.npc_items_offered = {}
        self.player_credits_offered = 0
        self.npc_credits_offered = 0
    
    def show_npc_inventory(self):
        """NPC의 인벤토리를 표시합니다."""
        print("\n" + "-"*50)
        print(f"[ {self.npc_inv.owner_name}이 팔고 있는 물품 ]")
        print("-"*50)
        
        if not self.npc_inv.items:
            print("판매 중인 아이템이 없습니다.")
            return []
        
        available_items = []
        for item_id, count in self.npc_inv.items.items():
            item_data = self.npc_inv.items_data.get(item_id, {})
            item_name = item_data.get('name', item_id)
            item_value = item_data.get('value', 0)
            print(f"  - {item_name} x{count} ({item_value}cr)")
            available_items.append((item_id, count, item_value))
        
        print(f"NPC 보유 크레딧: {self.npc_credits}cr")
        print("-"*50)
        return available_items
    
    def show_player_inventory(self):
        """플레이어의 인벤토리를 표시합니다."""
        print("\n" + "-"*50)
        print("[ 당신의 보유 물품 ]")
        print("-"*50)
        
        if not self.player_inv.items:
            print("판매할 아이템이 없습니다.")
        else:
            for item_id, count in self.player_inv.items.items():
                item_data = self.player_inv.items_data.get(item_id, {})
                item_name = item_data.get('name', item_id)
                item_value = item_data.get('value', 0)
                print(f"  - {item_name} x{count} ({item_value}cr)")
        
        print(f"보유 크레딧: {self.player_credits}cr")
        print("-"*50)
    
    def initiate_trade_menu(self):
        """거래 메뉴를 시작합니다."""
        while True:
            print("\n[ 거래 메뉴 ]")
            print("1. 물품 구매")
            print("2. 물품 판매")
            print("3. 거래 완료")
            print("4. 거래 취소")
            
            choice = input("선택: ").strip()
            
            if choice == '1':
                self.show_purchase_menu()
            elif choice == '2':
                self.show_sell_menu()
            elif choice == '3':
                if self.execute_trade():
                    return True
            elif choice == '4':
                print("\n거래를 취소했습니다.")
                return False
            else:
                print("유효한 선택이 아닙니다.")
    
    def show_purchase_menu(self):
        """구매 메뉴를 표시합니다."""
        items = self.show_npc_inventory()
        
        if not items:
            return
        
        print("\n구매할 물품을 선택하세요 (숫자 입력, 0 = 돌아가기):")
        for i, (item_id, count, value) in enumerate(items, 1):
            item_name = self.npc_inv.items_data.get(item_id, {}).get('name', item_id)
            print(f"{i}. {item_name} ({value}cr)")
        
        choice = input("선택: ").strip()
        
        if choice == '0':
            return
        
        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(items):
                item_id, count, value = items[choice_idx]
                quantity = input(f"몇 개를 구매하시겠습니까? (최대 {count}): ").strip()
                
                try:
                    qty = int(quantity)
                    if 1 <= qty <= count:
                        total_cost = value * qty
                        if total_cost <= self.player_credits:
                            self.player_items_offered[item_id] = qty
                            self.npc_credits_offered += total_cost
                            print(f"\n{item_name} x{qty}를 구매하기로 했습니다. (비용: {total_cost}cr)")
                        else:
                            print(f"오류: 크레딧이 부족합니다. (필요: {total_cost}cr, 보유: {self.player_credits}cr)")
                    else:
                        print(f"오류: 1-{count} 범위의 숫자를 입력하세요.")
                except ValueError:
                    print("오류: 숫자를 입력하세요.")
        except (ValueError, IndexError):
            print("오류: 유효한 선택을 입력하세요.")
    
    def show_sell_menu(self):
        """판매 메뉴를 표시합니다."""
        self.show_player_inventory()
        
        if not self.player_inv.items:
            return
        
        items_list = list(self.player_inv.items.items())
        print("\n판매할 물품을 선택하세요 (숫자 입력, 0 = 돌아가기):")
        for i, (item_id, count) in enumerate(items_list, 1):
            item_data = self.player_inv.items_data.get(item_id, {})
            item_name = item_data.get('name', item_id)
            item_value = item_data.get('value', 0)
            print(f"{i}. {item_name} x{count} ({item_value}cr/개)")
        
        choice = input("선택: ").strip()
        
        if choice == '0':
            return
        
        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(items_list):
                item_id, count = items_list[choice_idx]
                item_value = self.player_inv.items_data.get(item_id, {}).get('value', 0)
                item_name = self.player_inv.items_data.get(item_id, {}).get('name', item_id)
                
                quantity = input(f"몇 개를 판매하시겠습니까? (최대 {count}): ").strip()
                
                try:
                    qty = int(quantity)
                    if 1 <= qty <= count:
                        total_payment = item_value * qty
                        self.npc_items_offered[item_id] = qty
                        self.player_credits_offered += total_payment
                        print(f"\n{item_name} x{qty}를 판매하기로 했습니다. (수입: {total_payment}cr)")
                    else:
                        print(f"오류: 1-{count} 범위의 숫자를 입력하세요.")
                except ValueError:
                    print("오류: 숫자를 입력하세요.")
        except (ValueError, IndexError):
            print("오류: 유효한 선택을 입력하세요.")
    
    def execute_trade(self):
        """거래를 실행합니다."""
        if not self.player_items_offered and not self.npc_items_offered and \
           self.player_credits_offered == 0 and self.npc_credits_offered == 0:
            print("\n오류: 거래할 물품이나 크레딧이 없습니다.")
            return False
        
        print("\n" + "="*50)
        print("[ 거래 확인 ]")
        print("="*50)
        
        # 플레이어가 주는 것
        if self.npc_items_offered:
            print("\n플레이어가 받는 물품:")
            for item_id, qty in self.npc_items_offered.items():
                item_name = self.npc_inv.items_data.get(item_id, {}).get('name', item_id)
                print(f"  - {item_name} x{qty}")
        
        if self.npc_credits_offered > 0:
            print(f"\n플레이어가 주는 크레딧: {self.npc_credits_offered}cr")
        
        # NPC가 받는 것
        if self.player_items_offered:
            print("\nNPC가 받는 물품:")
            for item_id, qty in self.player_items_offered.items():
                item_name = self.player_inv.items_data.get(item_id, {}).get('name', item_id)
                print(f"  - {item_name} x{qty}")
        
        if self.player_credits_offered > 0:
            print(f"\nNPC가 받는 크레딧: {self.player_credits_offered}cr")
        
        print("\n" + "="*50)
        confirm = input("이 거래를 진행하시겠습니까? (yes/no): ").strip().lower()
        
        if confirm not in ['yes', 'y', '예']:
            print("거래를 취소했습니다.")
            return False
        
        # 아이템 이전
        for item_id, qty in self.npc_items_offered.items():
            self.npc_inv.transfer_item(self.player_inv, item_id, qty)
        
        for item_id, qty in self.player_items_offered.items():
            self.player_inv.transfer_item(self.npc_inv, item_id, qty)
        
        # 크레딧 이전
        self.player_credits += self.npc_credits_offered
        self.player_credits -= self.player_credits_offered
        self.npc_credits -= self.npc_credits_offered
        self.npc_credits += self.player_credits_offered
        
        print("\n✓ 거래가 완료되었습니다!")
        return True


def initiate_trade_with_npc(player_inv, npc_inv, player_credits, npc_credits):
    """NPC와의 거래를 시작합니다."""
    trade = Trade(player_inv, npc_inv, player_credits, npc_credits)
    return trade.initiate_trade_menu()
