"""
캐릭터 빌드 모듈
플레이어의 이름, 능력치, 외모를 커스터마이징합니다.
"""

from modules.interactive_menu import InteractiveMenu, ConfirmDialog, IncrementDecrement


class StatModifier:
    """능력치 수정 시스템 - 키보드 및 마우스 입력 지원"""
    
    def __init__(self, initial_points=20):
        self.STAT_NAMES = {
            'strength': {'display_name': '근력 (STR)', 'description': '신체 강인성과 무게 들기 능력'},
            'perception': {'display_name': '인지 (PER)', 'description': '감각과 주변 정보 인식 능력'},
            'endurance': {'display_name': '지구력 (END)', 'description': '신체 지속력과 피로 저항'},
            'charisma': {'display_name': '매력 (CHA)', 'description': '설득력과 카리스마'},
            'intelligence': {'display_name': '지능 (INT)', 'description': '학습능력과 논리적 판단'},
            'agility': {'display_name': '민첩 (AGI)', 'description': '반응속도와 손재주'},
            'neural_regen': {'display_name': '신경재생 (NEU)', 'description': '신경계 회복 및 정신력'}
        }
        self.BASE_VALUE = 10
        self.MIN_VALUE = 1
        self.MAX_VALUE = 20
        self.initial_points = initial_points
        
        # 기본값으로 초기화
        self.stats = {stat: self.BASE_VALUE for stat in self.STAT_NAMES.keys()}
        self.remaining_points = initial_points
    
    def get_stat_list(self):
        """능력치 목록을 번호와 함께 반환합니다."""
        return list(self.STAT_NAMES.keys())
    
    def show_current_stats(self):
        """현재 능력치를 표시합니다."""
        print("\n" + "="*80)
        print("[ 현재 능력치 ]")
        print("="*80)
        
        for i, stat_key in enumerate(self.get_stat_list(), 1):
            stat_name = self.STAT_NAMES[stat_key]['display_name']
            description = self.STAT_NAMES[stat_key]['description']
            current = self.stats[stat_key]
            change = current - self.BASE_VALUE
            change_str = f" (기본값 {self.BASE_VALUE}에서 {'+' if change > 0 else ''}{change})" if change != 0 else ""
            
            # 클릭 가능한 UI 시각화
            print(f"{i}. {stat_name:14} │ [{self._create_stat_bar(current)}] {current:2d} │ {description}{change_str}")
        
        print("-"*80)
        print(f"수정 가능 포인트: {self.remaining_points}")
        print("="*80)
    
    def _create_stat_bar(self, value, length=10):
        """능력치 바를 시각적으로 표현합니다."""
        filled = int((value / self.MAX_VALUE) * length)
        empty = length - filled
        return "█" * filled + "░" * empty
    
    def modify_stat_interactive(self, stat_index):
        """마우스/키보드 클릭 지원 능력치 수정 메뉴"""
        stat_key = self.get_stat_list()[stat_index]
        stat_name = self.STAT_NAMES[stat_key]['display_name']
        current_value = self.stats[stat_key]
        
        print(f"\n[ {stat_name} 수정 ]")
        print(f"설명: {self.STAT_NAMES[stat_key]['description']}")
        print(f"남은 포인트: {self.remaining_points}\n")
        
        # IncrementDecrement 사용
        incrementer = IncrementDecrement(
            current_value=current_value,
            min_val=self.MIN_VALUE,
            max_val=self.MAX_VALUE,
            step=1
        )
        
        new_value, confirmed = incrementer.get_value()
        
        if not confirmed:
            return False
        
        # 변화 계산
        change = new_value - current_value
        
        if change > 0:
            # 증가
            if self.remaining_points <= 0:
                print("오류: 수정 포인트가 없습니다.")
                return False
            self.stats[stat_key] = new_value
            self.remaining_points -= change
            print(f"✓ {stat_name}이 {current_value} → {new_value}로 증가했습니다. (포인트 소비: {change})")
        elif change < 0:
            # 감소
            self.stats[stat_key] = new_value
            self.remaining_points += abs(change)
            print(f"✓ {stat_name}이 {current_value} → {new_value}로 감소했습니다. (포인트 회복: {abs(change)})")
        
        return True
    
    def is_complete(self):
        """모든 포인트를 소비했는지 확인합니다."""
        return self.remaining_points == 0
    
    def get_final_stats(self):
        """최종 능력치를 반환합니다."""
        return self.stats.copy()


def show_character_creation_intro():
    """캐릭터 생성 인트로 화면을 표시합니다."""
    print("\n" + "="*70)
    print("        [ 인공용병 생성 시스템 ]")
    print("="*70)
    print("\n당신은 인공 수정과 배양 기술로 만들어진 인공용병입니다.")
    print("생체 공학 기술로 제조된 당신의 신체는 맞춤식 능력치를")
    print("가질 수 있습니다. 당신의 정체성을 선택해주세요.\n")


def input_character_name():
    """플레이어 이름을 입력받습니다."""
    print("="*70)
    print("        [ 이름 설정 ]")
    print("="*70)
    print("\n당신은 누구인가요? 당신의 이름을 지어주세요.")
    print("(영문, 한글 모두 가능 / 최대 20자)\n")
    
    while True:
        try:
            name = input("이름을 입력하세요: ").strip()
            if not name:
                print("오류: 이름을 입력해주세요.")
                continue
            if len(name) > 20:
                print("오류: 20자 이내로 입력해주세요.")
                continue
            
            # 확인
            confirm = input(f"\n당신의 이름은 '{name}'입니까? (yes/no): ").strip().lower()
            if confirm in ['yes', 'y', '예']:
                return name
            else:
                print("\n이름을 다시 입력해주세요.\n")
        except KeyboardInterrupt:
            return None


def distribute_stat_points():
    """플레이어가 능력치 포인트를 분배하도록 합니다."""
    print("\n" + "="*80)
    print("        [ 능력치 설정 ]")
    print("="*80)
    print("\n당신의 기본 능력을 설정합니다.")
    print("모든 능력치는 기본값 10에서 시작합니다.")
    print("20개의 수정 포인트를 사용하여 능력치를 조정하세요.")
    print("수정 포인트를 모두 소비해야만 다음으로 진행할 수 있습니다.\n")
    print("📌 팁: 숫자 입력 또는 메뉴에서 선택하여 능력치를 조정하세요.")
    print("     +/- 버튼으로 능력치 증가/감소, 능력치 바로 진행도 확인\n")
    input("계속하려면 엔터를 누르세요...")
    
    modifier = StatModifier(initial_points=20)
    stat_list = modifier.get_stat_list()
    
    while True:
        modifier.show_current_stats()
        
        if modifier.is_complete():
            print("\n✓ 모든 포인트를 소비했습니다!")
            print("다음으로 진행합니다...\n")
            return modifier.get_final_stats()
        
        # 인터랙티브 메뉴 생성
        menu_options = {}
        for i, stat_key in enumerate(stat_list):
            stat_name = modifier.STAT_NAMES[stat_key]['display_name']
            current = modifier.stats[stat_key]
            menu_options[stat_key] = f"{stat_name:14} (현재: {current})"
        
        menu = InteractiveMenu("수정할 능력치 선택", menu_options)
        choice = menu.get_choice("선택 (또는 '완료' 입력): ")
        
        if choice == '완료':
            if not modifier.is_complete():
                remaining = modifier.remaining_points
                print(f"\n오류: 아직 {remaining}개의 포인트를 사용해야 합니다.")
                input("계속하려면 엔터를 누르세요...")
            else:
                return modifier.get_final_stats()
            continue
        
        # 사용자가 특정 능력치 선택한 경우
        stat_index = list(menu_options.keys()).index(choice)
        input("\n계속하려면 엔터를 누르세요...")
        if modifier.modify_stat_interactive(stat_index):
            input("계속하려면 엔터를 누르세요...")


def show_appearance_menu():
    """플레이어의 외모를 선택하도록 합니다 - 인터랙티브 메뉴 지원"""
    print("\n" + "="*80)
    print("        [ 외모 설정 ]")
    print("="*80)
    print("\n당신의 외형을 선택하세요.")
    print("선택한 외모는 특정 능력치에 보너스를 제공합니다.\n")
    
    appearances = {
        '1': {
            'name': '전투형',
            'description': '근육질의 몸, 강인한 인상. 신체 강화에 최적화.',
            'bonus': {'strength': 2, 'perception': 0, 'endurance': 1, 'charisma': -1, 'intelligence': 0, 'agility': 0, 'neural_regen': 0}
        },
        '2': {
            'name': '민첩형',
            'description': '슬림한 체형, 날카로운 눈빛. 순발력과 반응속도 우수.',
            'bonus': {'strength': -1, 'perception': 1, 'endurance': 0, 'charisma': 0, 'intelligence': 0, 'agility': 2, 'neural_regen': 0}
        },
        '3': {
            'name': '지능형',
            'description': '균형잡힌 체형, 차분한 인상. 처리 능력 강화.',
            'bonus': {'strength': -1, 'perception': 1, 'endurance': 0, 'charisma': 0, 'intelligence': 2, 'agility': 0, 'neural_regen': 1}
        },
        '4': {
            'name': '감각형',
            'description': '민감한 신경계, 예민한 감각. 정보 수집 최적화.',
            'bonus': {'strength': 0, 'perception': 2, 'endurance': 0, 'charisma': 1, 'intelligence': 1, 'agility': 0, 'neural_regen': 1}
        }
    }
    
    # 인터랙티브 메뉴 생성
    menu_options = {}
    for key, appearance in appearances.items():
        bonus_list = []
        for stat, value in appearance['bonus'].items():
            if value > 0:
                bonus_list.append(f"{stat}+{value}")
            elif value < 0:
                bonus_list.append(f"{stat}{value}")
        bonus_str = " | " + ", ".join(bonus_list) if bonus_list else ""
        menu_options[key] = f"{appearance['name']} - {appearance['description']}{bonus_str}"
    
    menu = InteractiveMenu("외모 선택", menu_options)
    choice = menu.get_choice()
    
    if choice:
        return choice, appearances[choice]
    else:
        return None, None


def show_character_summary(name, stats, appearance_choice, appearance_data):
    """생성된 캐릭터 정보를 요약해서 보여줍니다."""
    print("\n" + "="*80)
    print("        [ 캐릭터 정보 확인 ]")
    print("="*80)
    
    if not name or not stats or not appearance_data:
        return None
    
    print(f"\n이름: {name}")
    print(f"외모: {appearance_data['name']}")
    print(f"설명: {appearance_data['description']}")
    print("\n최종 능력치:")
    print("-"*80)
    
    stat_names = {
        'strength': '근력 (STR)',
        'perception': '인지 (PER)',
        'endurance': '지구력 (END)',
        'charisma': '매력 (CHA)',
        'intelligence': '지능 (INT)',
        'agility': '민첩 (AGI)',
        'neural_regen': '신경재생 (NEU)'
    }
    
    final_stats = {}
    for key, display_name in stat_names.items():
        base = stats.get(key, 10)
        bonus = appearance_data['bonus'].get(key, 0)
        final = base + bonus
        final_stats[key] = final
        bonus_str = f" + {bonus}" if bonus > 0 else f" {bonus}" if bonus < 0 else ""
        print(f"{display_name:15} : {final:2d} ({base}{bonus_str})")
    
    print("-"*80)
    
    # ConfirmDialog 사용
    dialog = ConfirmDialog("\n이 설정으로 게임을 시작하시겠습니까?")
    if dialog.ask():
        return {
            'name': name,
            'attributes': final_stats,
            'appearance': appearance_data['name'],
            'appearance_choice': appearance_choice
        }
    else:
        return None


def create_character():
    """전체 캐릭터 생성 프로세스를 관리합니다."""
    show_character_creation_intro()
    input("\n계속하려면 엔터를 누르세요...")
    
    while True:
        # 1단계: 이름 짓기
        character_name = input_character_name()
        if character_name is None:
            return None
        
        input("\n계속하려면 엔터를 누르세요...")
        
        # 2단계: 능력치 분배
        stats = distribute_stat_points()
        if stats is None:
            return None
        
        input("\n계속하려면 엔터를 누르세요...")
        
        # 3단계: 외모 선택
        appearance_choice, appearance_data = show_appearance_menu()
        if appearance_choice is None:
            return None
        
        input("\n계속하려면 엔터를 누르세요...")
        
        # 4단계: 최종 확인
        character_info = show_character_summary(character_name, stats, appearance_choice, appearance_data)
        if character_info is not None:
            return character_info
        
        # 다시 설정하기 위해 루프 계속
        print("\n캐릭터 설정을 다시 진행합니다...\n")
        input("계속하려면 엔터를 누르세요...")
