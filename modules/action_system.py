"""
행동 실행 모듈
플레이어 행동을 처리하고 결과를 반영합니다.
능력치에 따른 효율성과 시간 경과를 관리합니다.
"""

import json
import os
import random


class ActionSystem:
    """행동 시스템을 관리하는 클래스"""
    
    def __init__(self, actions_file='data/actions.json'):
        self.actions_file = actions_file
        self.actions = self._load_actions()
    
    def _load_actions(self):
        """행동 데이터를 로드합니다."""
        if not os.path.exists(self.actions_file):
            print(f"오류: {self.actions_file}을 찾을 수 없습니다.")
            return {}
        
        try:
            with open(self.actions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('actions', {})
        except json.JSONDecodeError:
            print(f"오류: {self.actions_file} 파싱 실패")
            return {}
    
    def get_action(self, action_id):
        """행동 데이터를 조회합니다."""
        return self.actions.get(action_id, None)
    
    def check_requirements(self, action_id, player_attributes, current_location=None):
        """행동 수행 가능 여부를 확인합니다."""
        action = self.get_action(action_id)
        if not action:
            return False, f"존재하지 않는 행동입니다: {action_id}"
        
        requirements = action.get('requirements', {})
        
        # 위치 요구사항 확인
        if 'location' in requirements:
            required_location = requirements['location']
            if current_location != required_location:
                return False, f"이 행동은 {required_location}에서만 수행할 수 있습니다."
        
        # 능력치 요구사항 확인
        for attr, min_value in requirements.items():
            if attr.startswith('min_'):
                attr_name = attr.replace('min_', '')
                player_value = player_attributes.get(attr_name, 0)
                if player_value < min_value:
                    return False, f"{attr_name} 능력치가 부족합니다. (필요: {min_value}, 보유: {player_value})"
        
        return True, "행동 수행 가능"
    
    def calculate_efficiency(self, action_id, player_attributes):
        """플레이어 능력치에 따른 행동 효율성을 계산합니다.
        
        효율성은 0.5 ~ 1.5 범위로 계산됩니다.
        - 1.0 = 100% 효율 (기준)
        - < 1.0 = 효율 저하 (능력치 부족)
        - > 1.0 = 효율 증가 (능력치 초과)
        """
        action = self.get_action(action_id)
        if not action:
            return 1.0
        
        efficiency = action.get('efficiency', {})
        base = efficiency.get('base', 1.0)
        modifiers = efficiency.get('modifiers', {})
        
        # 능력치별 수정값 적용
        for attr, modifier in modifiers.items():
            player_value = player_attributes.get(attr, 10)
            
            # 기본값(10)을 중심으로 계산
            # 10 이상: 양수 보너스
            # 10 미만: 음수 페널티
            attr_difference = (player_value - 10) * 0.01  # 1 포인트 = 1%
            modification = attr_difference * modifier
            base += modification
        
        # 0.5 ~ 1.5 범위로 클램핑
        return max(0.5, min(1.5, base))
    
    def calculate_time_cost(self, action_id, efficiency=1.0):
        """행동의 실제 시간 비용을 계산합니다.
        
        효율성이 높을수록 시간이 덜 소모됩니다.
        time_cost = base_time / efficiency
        """
        action = self.get_action(action_id)
        if not action:
            return 0
        
        base_time = action.get('time_cost', 0)
        # 효율성이 높을수록 시간이 빨리 지남
        actual_time = base_time / efficiency
        return int(actual_time)
    
    def calculate_resource_changes(self, action_id, efficiency=1.0):
        """행동에 따른 리소스 변화를 계산합니다."""
        action = self.get_action(action_id)
        if not action:
            return {}
        
        effects = action.get('effects', {})
        changes = {}
        
        for resource, value in effects.items():
            # 효율성에 따라 효과 조정
            if value > 0:
                # 긍정적 효과는 효율성에 따라 증가
                adjusted_value = int(value * efficiency)
            else:
                # 부정적 효과는 효율성에 따라 감소
                adjusted_value = int(value / efficiency)
            
            changes[resource] = adjusted_value
        
        return changes
    
    def execute_action(self, action_id, player_data, time_manager, enzyme_system,
                      player_attributes, current_location=None):
        """행동을 실행합니다."""
        # 요구사항 확인
        can_execute, message = self.check_requirements(action_id, player_attributes, current_location)
        if not can_execute:
            print(f"\n✗ {message}")
            return False
        
        action = self.get_action(action_id)
        
        # 효율성 계산
        efficiency = self.calculate_efficiency(action_id, player_attributes)
        
        # 시간 비용 계산
        time_cost = self.calculate_time_cost(action_id, efficiency)
        
        # 리소스 변화 계산
        resource_changes = self.calculate_resource_changes(action_id, efficiency)
        
        # 행동 실행 메시지
        print(f"\n[ {action['name']} 실행 ]")
        print(f"설명: {action['description']}")
        print(f"효율성: {efficiency:.0%}")
        print(f"소요 시간: {time_cost // 60}시간 {time_cost % 60}분")
        
        # 확인
        confirm = input("\n진행하시겠습니까? (yes/no): ").strip().lower()
        if confirm not in ['yes', 'y', '예']:
            print("행동을 취소했습니다.")
            return False
        
        # 시간 경과
        time_manager.advance_time(time_cost)
        enzyme_system.advance_stability(time_cost)
        
        # 리소스 변화 적용
        for resource, change in resource_changes.items():
            if resource in player_data.get('resources', {}):
                current = player_data['resources'][resource]['current']
                max_val = player_data['resources'][resource]['max']
                new_value = max(0, min(max_val, current + change))
                player_data['resources'][resource]['current'] = new_value
                
                if change != 0:
                    change_str = f"+{change}" if change > 0 else str(change)
                    print(f"  {player_data['resources'][resource]['name']}: {change_str}")
        
        # 결과 표시
        print(f"\n✓ {action['name']}이 완료되었습니다!")
        time_manager.show_time()
        
        # 효소 상태 확인
        if enzyme_system.is_dead():
            print("\n🚨 치명적 오류: 생체 안정도가 0이 되었습니다!")
            print("당신은 전신 장기부전으로 사망했습니다...")
            return False
        elif enzyme_system.is_critical():
            print("\n⚠️ 경고: 생체 안정도가 위험 수준입니다!")
            enzyme_system.show_enzyme_status()
        
        return True
    
    def show_available_actions(self, player_attributes, current_location=None):
        """현재 수행 가능한 행동 목록을 표시합니다."""
        print("\n[ 사용 가능한 행동 ]")
        print("-"*50)
        
        available = []
        for action_id, action_data in self.actions.items():
            can_execute, _ = self.check_requirements(action_id, player_attributes, current_location)
            if can_execute:
                available.append((action_id, action_data))
                print(f"  - {action_data['name']}: {action_data['description']}")
        
        print("-"*50)
        return available
