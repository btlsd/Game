"""UI 시스템 모듈 - 메뉴 기반 인터페이스 제공."""

from modules.travel_manager import TravelManager

class UISystem:
    """메뉴 기반 사용자 인터페이스를 제공합니다."""
    
    def __init__(self, game_engine):
        self.game_engine = game_engine
        # game_engine.travel_manager 재사용
        if hasattr(game_engine, 'travel_manager') and game_engine.travel_manager:
            self.travel_manager = game_engine.travel_manager
        else:
            self.travel_manager = TravelManager()
    
    def show_location_menu(self):
        """현재 위치와 이동 메뉴를 표시합니다."""
        current_location_id = self.game_engine.get_current_location()
        current_location = self.travel_manager.get_location_info(current_location_id)
        
        if not current_location or not isinstance(current_location, dict):
            print("[오류] 현재 위치를 확인할 수 없습니다.")
            return
        
        while True:
            print(f"\n{'='*50}")
            print(f"[ 현재 위치: {current_location.get('name', 'Unknown')} ]")
            print(f"{'='*50}")
            print(f"지역: {current_location.get('region', 'Unknown')}")
            print(f"위험도: {current_location.get('danger_level', 0)}/6")
            print(f"\n{current_location.get('description', '')}")
            print(f"{'='*50}")
            
            # 리소스 현황
            self._show_quick_status()
            
            # 이동 가능 장소
            available_destinations = self.travel_manager.get_available_destinations(current_location_id)
            
            if not available_destinations:
                print("\n[이동 불가] 이동 가능한 장소가 없습니다.")
                return
            
            print(f"\n[ 이동 가능 장소 ]")
            for i, dest_id in enumerate(available_destinations, 1):
                dest = self.travel_manager.get_location_info(dest_id)
                if dest and isinstance(dest, dict):
                    print(f"{i}. {dest.get('name', 'Unknown')} (위험도: {dest.get('danger_level', 0)}/6)")
            
            print("0. 메뉴로 돌아가기")
            print(f"{len(available_destinations) + 1}. 현재 위치 정보 보기")
            print(f"{len(available_destinations) + 2}. 돌아가기")
            print(f"{'='*50}")
            
            choice = self._get_safe_input("선택: ")
            
            try:
                choice_num = int(choice)
                
                if choice_num == 0:
                    # 메뉴로 돌아가기
                    return
                elif choice_num == len(available_destinations) + 1:
                    # 현재 위치 상세 정보
                    self.travel_manager.show_location_info(current_location_id)
                    continue
                
                elif choice_num == len(available_destinations) + 2:
                    # 돌아가기
                    return
                
                elif 1 <= choice_num <= len(available_destinations):
                    destination_id = available_destinations[choice_num - 1]
                    
                    # 이동 확인
                    if self._confirm_travel(destination_id):
                        if self.travel_manager.travel(self.game_engine, destination_id):
                            current_location_id = destination_id
                            current_location = self.travel_manager.get_location_info(current_location_id)
                        else:
                            input("계속하려면 엔터를 누르세요...")
                    continue
                
                else:
                    print("[경고] 유효한 선택이 아닙니다.")
                    continue
            
            except ValueError:
                print("[경고] 숫자를 입력해주세요.")
                continue
    
    def _confirm_travel(self, destination_id):
        """이동 확인 대화를 표시합니다."""
        current_location_id = self.game_engine.get_current_location()
        cost = self.travel_manager.calculate_travel_cost(
            current_location_id, 
            destination_id, 
            self.game_engine.player_data.get('attributes', {})
        )
        
        if not cost or not isinstance(cost, dict):
            print("[오류] 이동 비용을 계산할 수 없습니다.")
            return False
        
        destination = self.travel_manager.get_location_info(destination_id)
        if not destination or not isinstance(destination, dict):
            print("[오류] 목적지를 찾을 수 없습니다.")
            return False
        
        print(f"\n{'='*50}")
        print(f"[ 이동 확인 ]")
        print(f"{'='*50}")
        print(f"목적지: {cost.get('destination_name', 'Unknown')}")
        print(f"위험도: {cost.get('danger_level', 0)}/6")
        print(f"\n이동 비용:")
        print(f"  - 시간: {cost.get('time_minutes', 0)}분 ({cost.get('time_minutes', 0) // 60}시간 {cost.get('time_minutes', 0) % 60}분)")
        print(f"  - 크레딧: {cost.get('credit_cost', 0)} cr")
        print(f"  - 스태미나: {int(cost.get('stamina_cost', 0))}")
        
        # 보유 자원 확인
        wallet = self.game_engine.player_data.get('wallet', {})
        current_credits = wallet.get('credits', 0) if isinstance(wallet, dict) else 0
        
        resources = self.game_engine.player_data.get('resources', {})
        stamina_res = resources.get('stamina', {})
        current_stamina = stamina_res.get('current', 0) if isinstance(stamina_res, dict) else 0
        
        print(f"\n현재 보유:")
        print(f"  - 크레딧: {current_credits} cr")
        print(f"  - 스태미나: {int(current_stamina)}")
        
        # 경고
        if current_credits < cost.get('credit_cost', 0):
            print(f"\n[경고] 크레딧이 {cost.get('credit_cost', 0) - current_credits} cr 부족합니다!")
        
        if current_stamina < cost.get('stamina_cost', 0):
            print(f"[경고] 스태미나가 {int(cost.get('stamina_cost', 0) - current_stamina)} 부족합니다!")
        
        print(f"{'='*50}")
        
        while True:
            choice = self._get_safe_input("이동하시겠습니까? (y/n, 0=취소): ").lower()
            if choice in ['y', 'yes', '예']:
                return True
            elif choice in ['n', 'no', '아니오', '0']:
                return False
            else:
                print("[경고] y 또는 n 또는 0을 입력해주세요.")
    
    def show_world_map(self):
        """세계 지도 메뉴를 표시합니다."""
        locations = self.travel_manager.get_all_locations()
        
        print(f"\n{'='*50}")
        print("[ 세계 지도 ]")
        print(f"{'='*50}")
        
        # 지역별 분류
        regions = {}
        for loc_id, loc in locations.items():
            if not isinstance(loc, dict):
                continue
            region = loc.get('region', 'Unknown')
            if region not in regions:
                regions[region] = []
            regions[region].append((loc_id, loc))
        
        # 지역별 표시
        regions_data = self.travel_manager.locations_data.get('regions', {}) if hasattr(self.travel_manager, 'locations_data') else {}
        for region_name, loc_list in regions.items():
            region_info = regions_data.get(region_name, {}) if isinstance(regions_data, dict) else {}
            print(f"\n[{region_info.get('name', region_name).upper() if isinstance(region_info, dict) else region_name.upper()}]")
            if isinstance(region_info, dict):
                print(f"{region_info.get('description', '')}\n")
            
            for loc_id, loc in sorted(loc_list, key=lambda x: x[1].get('tier', 0) if isinstance(x[1], dict) else 0):
                if not isinstance(loc, dict):
                    continue
                marker = "●" if loc_id == self.game_engine.get_current_location() else "○"
                print(f"  {marker} {loc.get('name', 'Unknown')} (위험도: {loc.get('danger_level', 0)}/6)")
        
        print(f"{'='*50}")
        print("\n더 자세한 정보를 보려면 이동 메뉴에서 현재 위치 정보를 선택하세요.")
    
    def show_travel_history(self):
        """이동 기록을 표시합니다."""
        if not hasattr(self.travel_manager, 'travel_history') or not self.travel_manager.travel_history:
            print("\n이동 기록이 없습니다.")
            return
        
        print(f"\n{'='*50}")
        print("[ 이동 기록 ]")
        print(f"{'='*50}")
        
        for record in self.travel_manager.travel_history:
            from_loc = self.travel_manager.get_location_info(record.get('from'))
            to_loc = self.travel_manager.get_location_info(record.get('to'))
            cost = record.get('cost', {})
            
            from_name = from_loc.get('name', 'Unknown') if isinstance(from_loc, dict) else 'Unknown'
            to_name = to_loc.get('name', 'Unknown') if isinstance(to_loc, dict) else 'Unknown'
            
            print(f"이동 #{record.get('timestamp', '?')}: {from_name} → {to_name}")
            print(f"  비용: {cost.get('credit_cost', 0)} cr | 스태미나: {int(cost.get('stamina_cost', 0))} | 시간: {cost.get('time_minutes', 0)}분")
        
        print(f"{'='*50}\n")
    
    def _show_quick_status(self):
        """빠른 상태 정보를 표시합니다."""
        resources = self.game_engine.player_data.get('resources', {})
        wallet = self.game_engine.player_data.get('wallet', {})
        enzyme = self.game_engine.enzyme_system
        
        print("\n[ 현재 상태 ]")
        
        # HP
        if 'hp' in resources and isinstance(resources['hp'], dict):
            hp = resources['hp']
            hp_bar = self._create_bar(hp.get('current', 0), hp.get('max', 1), 20)
            print(f"신체: [{hp_bar}] {int(hp.get('current', 0))}/{int(hp.get('max', 0))}")
        
        # 정신력
        if 'mental' in resources and isinstance(resources['mental'], dict):
            mental = resources['mental']
            mental_bar = self._create_bar(mental.get('current', 0), mental.get('max', 1), 20)
            print(f"정신: [{mental_bar}] {int(mental.get('current', 0))}/{int(mental.get('max', 0))}")
        
        # 스태미나
        if 'stamina' in resources and isinstance(resources['stamina'], dict):
            stamina = resources['stamina']
            stamina_bar = self._create_bar(stamina.get('current', 0), stamina.get('max', 1), 20)
            print(f"스태미나: [{stamina_bar}] {int(stamina.get('current', 0))}/{int(stamina.get('max', 0))}")
        
        # 효소 안정도
        if enzyme:
            enzyme_pct = enzyme.get_stability_percentage()
            enzyme_bar = self._create_bar(enzyme_pct, 100, 20)
            print(f"효소: [{enzyme_bar}] {enzyme_pct:.1f}%")
        
        # 크레딧
        credits = wallet.get('credits', 0) if isinstance(wallet, dict) else 0
        print(f"크레딧: {credits} cr")
    
    def _create_bar(self, current, max_val, length=20):
        """진행 막대를 생성합니다."""
        if max_val == 0 or not isinstance(max_val, (int, float)):
            return "=" * length
        
        try:
            filled = int((float(current) / float(max_val)) * length)
        except (ValueError, TypeError, ZeroDivisionError):
            return "?" * length
        
        empty = length - filled
        
        # 위험도에 따른 색상 (텍스트 기반)
        try:
            pct = (float(current) / float(max_val)) * 100
        except (ValueError, TypeError, ZeroDivisionError):
            pct = 0
        
        if pct > 50:
            symbol = "="
        elif pct > 25:
            symbol = "-"
        else:
            symbol = "!"
        
        return (symbol * filled) + (" " * empty)
    
    def _get_safe_input(self, prompt):
        """안전한 입력을 받습니다."""
        try:
            return input(prompt)
        except (EOFError, KeyboardInterrupt):
            return ""
