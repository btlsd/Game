"""
시간 모듈
게임 내 시간 시스템을 관리합니다.
"""


class TimeManager:
    """게임 내 시간을 관리하는 클래스"""
    
    def __init__(self, world_state):
        self.state = world_state.get('world', {})
        self.time_data = self.state.get('time', {})
        self.day = self.time_data.get('day', 1)
        self.hour = self.time_data.get('hour', 9)
        self.minute = self.time_data.get('minute', 0)
        self.date_str = self.time_data.get('date', '2250-01-15')
    
    def advance_time(self, minutes):
        """시간을 진행시킵니다."""
        self.minute += minutes
        
        # 분을 시간으로 변환
        if self.minute >= 60:
            hours_to_add = self.minute // 60
            self.minute = self.minute % 60
            self.hour += hours_to_add
        
        # 시간을 일로 변환
        if self.hour >= 24:
            days_to_add = self.hour // 24
            self.hour = self.hour % 24
            self.day += days_to_add
    
    def get_current_time_str(self):
        """현재 시간을 문자열로 반환합니다."""
        return f"Day {self.day} - {self.hour:02d}:{self.minute:02d}"
    
    def get_time_period(self):
        """현재 시간대를 반환합니다 (아침/낮/저녁/밤)."""
        if 6 <= self.hour < 12:
            return "아침"
        elif 12 <= self.hour < 18:
            return "낮"
        elif 18 <= self.hour < 21:
            return "저녁"
        else:
            return "밤"
    
    def is_sleeping_time(self):
        """현재 시간이 수면 시간인지 확인합니다."""
        return self.hour < 6 or self.hour >= 21
    
    def show_time(self):
        """현재 시간을 표시합니다."""
        period = self.get_time_period()
        print(f"\n[시간] {self.get_current_time_str()} ({period})")
    
    def to_dict(self):
        """시간 데이터를 딕셔너리로 변환합니다."""
        return {
            'day': self.day,
            'hour': self.hour,
            'minute': self.minute,
            'date': self.date_str
        }
    
    @staticmethod
    def from_dict(data):
        """딕셔너리로부터 시간 데이터를 로드합니다."""
        system = TimeManager({'world': {'time': data}})
        return system


class EnzymeSystem:
    """효소 시스템을 관리하는 클래스"""
    
    def __init__(self):
        self.max_stability = 72 * 60  # 72시간을 분 단위로 (4320분)
        self.current_stability = self.max_stability
        self.last_enzyme_injection = 0
    
    def advance_stability(self, minutes):
        """시간 경과에 따라 효소 안정도를 감소시킵니다."""
        self.current_stability = max(0, self.current_stability - minutes)
    
    def inject_enzyme(self, hours=72):
        """효소를 투여받습니다."""
        self.current_stability = hours * 60  # 시간을 분으로 변환
    
    def get_stability_percentage(self):
        """현재 안정도를 퍼센트로 반환합니다."""
        return (self.current_stability / self.max_stability) * 100
    
    def get_remaining_time_str(self):
        """남은 시간을 문자열로 반환합니다."""
        hours = self.current_stability // 60
        minutes = self.current_stability % 60
        return f"{int(hours)}시간 {int(minutes)}분"
    
    def is_critical(self):
        """효소 안정도가 위험 수준인지 확인합니다."""
        return self.current_stability < 12 * 60  # 12시간 이하
    
    def is_dead(self):
        """효소 안정도가 0이 되었는지 확인합니다."""
        return self.current_stability <= 0
    
    def show_enzyme_status(self):
        """효소 상태를 표시합니다."""
        percentage = self.get_stability_percentage()
        remaining = self.get_remaining_time_str()
        
        print("\n" + "="*50)
        print("[ 생체 안정도 (K-하이드롤레이즈) ]")
        print("="*50)
        
        # 프로그레스 바
        bar_length = 30
        filled = int(bar_length * percentage / 100)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        if percentage > 50:
            print(f"[{bar}] {percentage:.1f}%")
        elif percentage > 25:
            print(f"[{bar}] {percentage:.1f}% ⚠️")
        else:
            print(f"[{bar}] {percentage:.1f}% 🚨")
        
        print(f"남은 시간: {remaining}")
        print("="*50 + "\n")
    
    def to_dict(self):
        """효소 데이터를 딕셔너리로 변환합니다."""
        return {
            'current_stability': self.current_stability,
            'max_stability': self.max_stability
        }
    
    @staticmethod
    def from_dict(data):
        """딕셔너리로부터 효소 데이터를 로드합니다."""
        system = EnzymeSystem()
        system.current_stability = data.get('current_stability', system.max_stability)
        return system
