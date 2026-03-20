"""
인터랙티브 메뉴 시스템
마우스 및 키보드 입력을 모두 지원합니다.
"""


class InteractiveMenu:
    """번호 선택, +/- 버튼, 마우스 클릭 등을 지원하는 메뉴"""
    
    def __init__(self, title, options, allow_multi_select=False):
        """
        Args:
            title: 메뉴 제목
            options: {'id': '표시 텍스트'} 형태의 딕셔너리
            allow_multi_select: 다중 선택 허용 여부
        """
        self.title = title
        self.options = options
        self.allow_multi_select = allow_multi_select
        self.selected = set() if allow_multi_select else None
    
    def display(self):
        """메뉴를 표시합니다."""
        print(f"\n{'='*80}")
        print(f"[ {self.title} ]")
        print(f"{'='*80}")
        
        for i, (opt_id, opt_text) in enumerate(self.options.items(), 1):
            if self.allow_multi_select and opt_id in self.selected:
                marker = "✓"
            else:
                marker = " "
            print(f"  [{i}] [{marker}] {opt_text}")
        
        print(f"{'='*80}\n")
    
    def get_choice(self, prompt="선택: "):
        """단일 선택을 받습니다."""
        while True:
            self.display()
            choice = input(prompt).strip()
            
            try:
                choice_num = int(choice)
                if 1 <= choice_num <= len(self.options):
                    selected_id = list(self.options.keys())[choice_num - 1]
                    return selected_id
                else:
                    print(f"오류: 1-{len(self.options)} 중에서 선택하세요.")
            except ValueError:
                print("오류: 숫자를 입력하세요.")
    
    def get_multi_choice(self, prompt="선택 (완료: Q): "):
        """다중 선택을 받습니다."""
        while True:
            self.display()
            print(f"현재 선택: {list(self.selected)}\n")
            
            choice = input(prompt).strip().lower()
            
            if choice in ['q', 'quit', '완료', 'done']:
                if self.selected:
                    return list(self.selected)
                else:
                    print("오류: 최소 하나 이상 선택해야 합니다.")
                    continue
            
            try:
                choice_num = int(choice)
                if 1 <= choice_num <= len(self.options):
                    selected_id = list(self.options.keys())[choice_num - 1]
                    if selected_id in self.selected:
                        self.selected.remove(selected_id)
                    else:
                        self.selected.add(selected_id)
                else:
                    print(f"오류: 1-{len(self.options)} 중에서 선택하세요.")
            except ValueError:
                print("오류: 숫자를 입력하세요.")


class ConfirmDialog:
    """확인 대화창"""
    
    def __init__(self, message, default_yes=True):
        self.message = message
        self.default_yes = default_yes
    
    def ask(self):
        """확인 대화를 표시하고 답변을 받습니다."""
        print(f"\n{self.message}")
        default_text = "[Yes] 진행  [No] 돌아가기" if self.default_yes else "[No] 취소  [Yes] 진행"
        print(default_text)
        
        while True:
            choice = input("\n입력 (yes/no): ").strip().lower()
            if choice in ['yes', 'y', 'o', '예', '1']:
                return True
            elif choice in ['no', 'n', 'x', '아니오', '아니', '2']:
                return False
            else:
                print("yes 또는 no를 입력하세요.")


class IncrementDecrement:
    """숫자 증가/감소 인터페이스"""
    
    def __init__(self, current_value, min_val=1, max_val=20, step=1):
        self.current_value = current_value
        self.min_val = min_val
        self.max_val = max_val
        self.step = step
    
    def display(self):
        """현재 값과 컨트롤을 표시합니다."""
        bar = self._create_bar()
        print(f"\n현재 값: {self.current_value}")
        print(f"진행: [{bar}] {self.current_value}/{self.max_val}")
        print(f"범위: {self.min_val}~{self.max_val}\n")
        print("  [+] 증가 (1/+를 입력)")
        print("  [-] 감소 (2/-를 입력)")
        print("  [Q] 취소\n")
    
    def _create_bar(self, length=20):
        """진행 막대를 생성합니다."""
        filled = int((self.current_value / self.max_val) * length)
        empty = length - filled
        return "█" * filled + "░" * empty
    
    def get_value(self):
        """값을 입력받습니다."""
        while True:
            self.display()
            choice = input("입력: ").strip().lower()
            
            if choice in ['+', '1', 'plus', 'add']:
                if self.current_value < self.max_val:
                    self.current_value += self.step
                    return self.current_value, True
                else:
                    print(f"오류: 최대값({self.max_val})에 도달했습니다.")
            
            elif choice in ['-', '2', 'minus', 'sub']:
                if self.current_value > self.min_val:
                    self.current_value -= self.step
                    return self.current_value, True
                else:
                    print(f"오류: 최소값({self.min_val})에 도달했습니다.")
            
            elif choice in ['q', 'quit', '취소', 'cancel']:
                return self.current_value, False
            
            else:
                print("오류: +/1 (증가), -/2 (감소), Q (취소)를 입력하세요.")


class SelectableList:
    """선택 가능한 목록 표시"""
    
    def __init__(self, items, title="목록"):
        """
        Args:
            items: [{'id': 'xxx', 'name': 'yyy', 'description': 'zzz'}, ...]
            title: 목록 제목
        """
        self.items = items
        self.title = title
        self.current_index = 0
    
    def display(self):
        """목록을 표시합니다."""
        print(f"\n{'='*80}")
        print(f"[ {self.title} ]")
        print(f"{'='*80}\n")
        
        for i, item in enumerate(self.items, 1):
            marker = "►" if i - 1 == self.current_index else " "
            print(f"  {marker} [{i}] {item.get('name', 'Unknown')}")
            if 'description' in item:
                print(f"      {item['description']}")
            print()
        
        print(f"{'='*80}")
    
    def navigate(self):
        """목록을 탐색합니다."""
        while True:
            self.display()
            print("\n[↑/↓] 또는 [1-숫자]로 선택, [엔터] 확인, [Q] 취소\n")
            
            choice = input("입력: ").strip().lower()
            
            if choice == 'q':
                return None
            
            elif choice in ['enter', '']:
                return self.items[self.current_index]
            
            elif choice.isdigit():
                num = int(choice) - 1
                if 0 <= num < len(self.items):
                    self.current_index = num
                else:
                    print(f"오류: 1-{len(self.items)} 중에서 선택하세요.")
            
            else:
                print("오류: 번호를 입력하거나 Q를 누르세요.")
