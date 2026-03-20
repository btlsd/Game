import json
import os
from modules.time_manager import TimeManager

class TravelManager:
    """장소 간 이동을 관리하는 모듈."""
    
    def __init__(self, locations_path='data/locations.json', travel_costs_path='data/travel_costs.json'):
        self.locations_data = self._load_json(locations_path)
        self.travel_costs_data = self._load_json(travel_costs_path)
        self.travel_history = []
    
    def _load_json(self, path):
        """JSON 파일을 로드합니다."""
        if not os.path.exists(path):
            print(f"오류: {path} 파일을 찾을 수 없습니다.")
            return {}
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            print(f"오류: {path}를 파싱할 수 없습니다. {e}")
            return {}
    
    def get_location_info(self, location_id):
        """특정 장소의 정보를 반환합니다."""
        return self.locations_data.get('locations', {}).get(location_id)
    
    def get_all_locations(self):
        """모든 장소를 반환합니다."""
        return self.locations_data.get('locations', {})
    
    def get_available_destinations(self, current_location):
        """현재 위치에서 갈 수 있는 목적지 목록을 반환합니다."""
        location = self.get_location_info(current_location)
        if not location:
            return []
        return location.get('connections', [])
    
    def calculate_travel_cost(self, current_location, destination, player_attributes):
        """이동 비용을 계산합니다 (시간, 크레딧, 스태미나)."""
        route = self.travel_costs_data.get('route_distances', {}).get(current_location, {}).get(destination)
        
        if not route:
            return None
        
        # 기본 값
        travel_time = route.get('time', 30)  # 분 단위
        base_credits = route.get('base_cost', 50)
        
        # 목적지 위험도에 따른 배수
        dest_location = self.get_location_info(destination)
        if not dest_location:
            return None
        
        danger_level = dest_location.get('danger_level', 1)
        mechanics = self.travel_costs_data.get('travel_mechanics', {})
        danger_multipliers = mechanics.get('modifiers', {}).get('danger_level_multiplier', {})
        danger_multiplier = danger_multipliers.get(str(danger_level), 1.0)
        
        # 속성 보너스 계산
        agility_attr = player_attributes.get('agility', {})
        endurance_attr = player_attributes.get('endurance', {})
        
        agility = agility_attr.get('value', 10) if isinstance(agility_attr, dict) else 10
        endurance = endurance_attr.get('value', 10) if isinstance(endurance_attr, dict) else 10
        
        modifiers = mechanics.get('modifiers', {})
        agility_bonus = modifiers.get('agility_bonus', {})
        endurance_bonus = modifiers.get('endurance_bonus', {})
        
        # 이동 시간 계산 (민첩함과 지구력이 감소)
        agility_time_bonus = agility_bonus.get('time_reduction_per_point', 1.5) if isinstance(agility_bonus, dict) else 1.5
        endurance_time_bonus = endurance_bonus.get('time_reduction_per_point', 0.5) if isinstance(endurance_bonus, dict) else 0.5
        travel_time = max(10, travel_time - (agility - 10) * agility_time_bonus - (endurance - 10) * endurance_time_bonus)
        
        # 스태미나 비용 계산
        agility_stamina_bonus = agility_bonus.get('stamina_reduction_per_point', 1.0) if isinstance(agility_bonus, dict) else 1.0
        endurance_stamina_bonus = endurance_bonus.get('stamina_reduction_per_point', 1.5) if isinstance(endurance_bonus, dict) else 1.5
        base_stamina = 10 if route.get('distance') == 'adjacent' else (20 if route.get('distance') == 'nearby' else 35)
        stamina_cost = max(5, base_stamina - (agility - 10) * agility_stamina_bonus - (endurance - 10) * endurance_stamina_bonus)
        
        # 크레딧 비용 (위험도 배수 적용)
        credit_cost = int(base_credits * danger_multiplier)
        
        return {
            'time_minutes': int(travel_time),
            'credit_cost': credit_cost,
            'stamina_cost': int(stamina_cost),
            'destination': destination,
            'destination_name': dest_location.get('name', 'Unknown'),
            'danger_level': dest_location.get('danger_level', 0)
        }
    
    def travel(self, game_engine, destination):
        """목적지로 이동합니다."""
        current_location = game_engine.get_current_location()
        
        if current_location == destination:
            print("[경고] 이미 그곳에 있습니다.")
            return False
        
        # 이동 가능 여부 확인
        available = self.get_available_destinations(current_location)
        if destination not in available:
            print(f"[경고] '{destination}'으로 직접 이동할 수 없습니다.")
            return False
        
        # 비용 계산
        cost = self.calculate_travel_cost(current_location, destination, game_engine.player_data.get('attributes', {}))
        if not cost:
            print("[경고] 이동 경로를 찾을 수 없습니다.")
            return False
        
        # 비용 확인
        wallet = game_engine.player_data.get('wallet', {})
        current_credits = wallet.get('credits', 0) if isinstance(wallet, dict) else 0
        
        resources = game_engine.player_data.get('resources', {})
        stamina_res = resources.get('stamina', {})
        current_stamina = stamina_res.get('current', 0) if isinstance(stamina_res, dict) else 0
        
        if current_credits < cost['credit_cost']:
            print(f"[경고] 크레딧이 부족합니다. 필요: {cost['credit_cost']}, 보유: {current_credits}")
            return False
        
        if current_stamina < cost['stamina_cost']:
            print(f"[경고] 스태미나가 부족합니다. 필요: {cost['stamina_cost']}, 보유: {int(current_stamina)}")
            return False
        
        # 이동 수행
        print(f"\n[이동 중...] {cost['destination_name']}로 이동 중입니다.")
        print(f"예상 시간: {cost['time_minutes']}분 | 비용: {cost['credit_cost']} cr | 스태미나: {cost['stamina_cost']}")
        
        # 시간 소모
        hours = cost['time_minutes'] // 60
        minutes = cost['time_minutes'] % 60
        if game_engine.time_manager:
            game_engine.time_manager.advance_time(hours, minutes)
        
        # 크레딧 소모
        if 'wallet' in game_engine.player_data and isinstance(game_engine.player_data['wallet'], dict):
            game_engine.player_data['wallet']['credits'] = current_credits - cost['credit_cost']
        
        # 스태미나 소모
        game_engine.update_resource('stamina', -cost['stamina_cost'])
        
        # 효소 안정도 감소 (장거리일수록 더 빨리 감소)
        enzyme_drain = max(1, int(cost['stamina_cost']) // 10)
        if game_engine.enzyme_system:
            game_engine.enzyme_system.drain_stability(enzyme_drain)
        
        # 위치 업데이트
        if 'world' in game_engine.world_state and isinstance(game_engine.world_state['world'], dict):
            game_engine.world_state['world']['current_location'] = destination
        
        # 이동 기록
        self._record_travel(current_location, destination, cost)
        
        print(f"[성공] {cost['destination_name']}에 도착했습니다.")
        if game_engine.enzyme_system:
            print(f"효소 안정도: {game_engine.enzyme_system.get_stability_percentage():.1f}% | 보유 크레딧: {game_engine.player_data.get('wallet', {}).get('credits', 0)} cr\n")
        else:
            print(f"보유 크레딧: {game_engine.player_data.get('wallet', {}).get('credits', 0)} cr\n")
        
        return True
    
    def _record_travel(self, origin, destination, cost):
        """이동 기록을 저장합니다."""
        self.travel_history.append({
            'from': origin,
            'to': destination,
            'cost': cost,
            'timestamp': len(self.travel_history) + 1
        })
    
    def show_location_info(self, location_id):
        """장소의 상세 정보를 출력합니다."""
        location = self.get_location_info(location_id)
        if not location or not isinstance(location, dict):
            print("[경고] 장소를 찾을 수 없습니다.")
            return
        
        print(f"\n{'='*50}")
        print(f"[ {location.get('name', 'Unknown').upper()} ]")
        print(f"{'='*50}")
        print(f"지역: {location.get('region', 'Unknown')}")
        print(f"유형: {location.get('type', 'Unknown')}")
        print(f"위험도: {location.get('danger_level', 0)}/6")
        print(f"\n설명:\n{location.get('description', 'N/A')}")
        
        services = location.get('services', [])
        if services and isinstance(services, list):
            print(f"\n이용 가능 서비스: {', '.join(services)}")
        
        connections = location.get('connections', [])
        if connections and isinstance(connections, list):
            print(f"\n이동 가능 장소:")
            for conn in connections:
                conn_info = self.get_location_info(conn)
                if conn_info and isinstance(conn_info, dict):
                    print(f"  - {conn_info.get('name', 'Unknown')}")
        
        print(f"{'='*50}\n")
