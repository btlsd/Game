"""GUI 기반 대시보드 모듈 (Tkinter)"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import json
import os


class LaunchingMenuGUI:
    """게임 런칭 메뉴 GUI"""
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SF 일상 시뮬레이션")
        self.root.geometry("400x300")
        self.root.attributes('-topmost', True)
        self.root.focus_force()
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)
        
        self.selected_action = None
        self._create_menu()
    
    def _create_menu(self):
        """메인 메뉴 UI 생성"""
        # 제목
        title_label = tk.Label(self.root, text="SF 일상 시뮬레이션", 
                              font=("Arial", 20, "bold"))
        title_label.pack(pady=30)
        
        # 버튼 프레임
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        # 새로 시작 버튼
        new_game_btn = tk.Button(button_frame, text="새로 시작", width=25, height=2,
                                command=self.on_new_game)
        new_game_btn.pack(pady=5)
        
        # 불러오기 버튼
        load_game_btn = tk.Button(button_frame, text="불러오기", width=25, height=2,
                                 command=self.on_load_game)
        load_game_btn.pack(pady=5)
        
        # 설정 버튼
        settings_btn = tk.Button(button_frame, text="설정", width=25, height=2,
                               command=self.on_settings)
        settings_btn.pack(pady=5)
        
        # 종료 버튼
        exit_btn = tk.Button(button_frame, text="종료", width=25, height=2,
                           command=self.on_exit)
        exit_btn.pack(pady=5)
    
    def on_new_game(self):
        """새 게임 시작"""
        self.selected_action = "new_game"
        self.root.destroy()
    
    def on_load_game(self):
        """게임 불러오기"""
        self.selected_action = "load_game"
        self.root.destroy()
    
    def on_settings(self):
        """설정"""
        self.selected_action = "settings"
        messagebox.showinfo("설정", "설정 기능은 준비 중입니다.")
    
    def on_exit(self):
        """게임 종료"""
        self.selected_action = "exit"
        self.root.destroy()
    
    def run(self):
        """메뉴 실행"""
        self.root.mainloop()
        return self.selected_action


class GameGUI:
    def __init__(self, is_new_game=True, slot_num=None):
        self.is_new_game = is_new_game
        self.slot_num = slot_num
        self.engine = None
        self.root = None
        self.status_win = None
        self.inv_win = None
        self.location_win = None
        self.dialogue_win = None
        self.log_messages = []
    
    def start_game(self):
        """게임 시작"""
        if self.is_new_game:
            # 새 게임: 슬롯 선택 → 캐릭터 생성 → 오프닝 → 메인 메뉴
            self._show_slot_selection()
        else:
            # 불러오기: 슬롯 선택 → 게임 로드 → 메인 메뉴
            self._show_load_slot_selection()
    
    def _show_slot_selection(self):
        """새 게임용 슬롯 선택 창 표시"""
        slot_win = tk.Tk()
        slot_win.title("저장 슬롯 선택 - 새로 시작")
        slot_win.geometry("400x300")
        slot_win.attributes('-topmost', True)
        slot_win.focus_force()
        slot_win.protocol("WM_DELETE_WINDOW", lambda: None)

        # 제목
        title_label = tk.Label(slot_win, text="게임을 저장할 슬롯을 선택하세요", font=("Arial", 16, "bold"))
        title_label.pack(pady=20)

        # 슬롯 버튼들
        slots_frame = tk.Frame(slot_win)
        slots_frame.pack(pady=20)

        def select_slot(slot_num):
            self.slot_num = slot_num
            slot_win.destroy()
            time.sleep(0.3)
            self._run_opening_sequence()

        for i in range(1, 4):
            slot_frame = tk.Frame(slots_frame)
            slot_frame.pack(pady=5)

            # 슬롯 정보 확인
            slot_file = f"data/slot{i}.json"

            if os.path.exists(slot_file):
                try:
                    with open(slot_file, 'r', encoding='utf-8') as f:
                        slot_data = json.load(f)
                    player_name = slot_data.get('player_info', {}).get('name', 'Unknown')
                    slot_text = f"슬롯 {i}: {player_name} (저장됨 - 덮어쓰기)"
                except:
                    slot_text = f"슬롯 {i}: 손상된 세이브 파일"
            else:
                slot_text = f"슬롯 {i}: 빈 슬롯"

            slot_btn = tk.Button(slot_frame, text=slot_text, width=35,
                               command=lambda num=i: select_slot(num))
            slot_btn.pack()

        # 취소 버튼
        cancel_btn = tk.Button(slot_win, text="취소", command=lambda: self._on_slot_cancel(slot_win))
        cancel_btn.pack(pady=10)

        slot_win.mainloop()
    
    def _show_load_slot_selection(self):
        """불러오기용 슬롯 선택 창 표시"""
        slot_win = tk.Tk()
        slot_win.title("게임 불러오기")
        slot_win.geometry("400x300")
        slot_win.attributes('-topmost', True)
        slot_win.focus_force()
        slot_win.protocol("WM_DELETE_WINDOW", lambda: None)

        # 제목
        title_label = tk.Label(slot_win, text="불러올 게임을 선택하세요", font=("Arial", 16, "bold"))
        title_label.pack(pady=20)

        # 슬롯 버튼들
        slots_frame = tk.Frame(slot_win)
        slots_frame.pack(pady=20)

        def select_slot(slot_num):
            self.slot_num = slot_num
            slot_win.destroy()
            time.sleep(0.3)
            self._load_game_from_slot(slot_num)

        has_savefile = False
        for i in range(1, 4):
            slot_frame = tk.Frame(slots_frame)
            slot_frame.pack(pady=5)

            # 슬롯 정보 확인
            slot_file = f"data/slot{i}.json"

            if os.path.exists(slot_file):
                try:
                    with open(slot_file, 'r', encoding='utf-8') as f:
                        slot_data = json.load(f)
                    player_name = slot_data.get('player_info', {}).get('name', 'Unknown')
                    slot_text = f"슬롯 {i}: {player_name} (저장됨)"
                    has_savefile = True
                except:
                    slot_text = f"슬롯 {i}: 손상된 세이브 파일"
            else:
                slot_text = f"슬롯 {i}: 빈 슬롯"

            slot_btn = tk.Button(slot_frame, text=slot_text, width=35,
                               command=lambda num=i: select_slot(num))
            # 빈 슬롯은 비활성화
            if not os.path.exists(slot_file):
                slot_btn.config(state="disabled")
            slot_btn.pack()

        if not has_savefile:
            tk.Label(slot_win, text="저장된 게임이 없습니다.", font=("Arial", 12), fg="red").pack(pady=10)

        # 취소 버튼
        cancel_btn = tk.Button(slot_win, text="취소", command=lambda: self._on_slot_cancel(slot_win))
        cancel_btn.pack(pady=10)

        slot_win.mainloop()
    
    def _on_slot_cancel(self, window):
        """슬롯 선택 취소"""
        window.destroy()
        # 게임 종료 (런칭 메뉴로는 돌아가지 않음, 대신 프로세스 종료)
        import sys
        sys.exit(0)
    
    def _load_game_from_slot(self, slot_num):
        """특정 슬롯에서 게임 로드"""
        from engine import GameEngine

        # 엔진 초기화 (커스텀 저장 경로 사용)
        self.engine = GameEngine(save_path=f"data/slot{slot_num}.json",
                               world_save_path=f"data/world_state_slot{slot_num}.json")

        # 게임 로드
        if self.engine.load_game():
            # 메인 GUI 초기화
            self._initialize_main_gui()
        else:
            messagebox.showerror("오류", "세이브 파일을 불러올 수 없습니다.")
            self._show_load_slot_selection()  # 다시 슬롯 선택으로 돌아감

    def _run_opening_sequence(self):
        """새 게임 오프닝 시퀀스 실행"""
        from engine import GameEngine
        
        # 엔진 초기화 (새 게임용)
        self.engine = GameEngine(save_path=f"data/slot{self.slot_num}.json",
                                world_save_path=f"data/world_state_slot{self.slot_num}.json")

        # 1. 로딩바 창
        self._show_loading_window()

        # 2. 캐릭터 생성 창 (여기서 정보를 입력받음)
        char_info = self._show_character_creation_window()
        if not char_info:
            return  # 생성 취소됨

        # 3. 입력받은 정보로 게임 초기화
        self._initialize_game_with_character(char_info)

        # 4. NPC 대화 창
        self._show_opening_dialogue()

        # 5. 메인 GUI 초기화
        self._initialize_main_gui()

    def _initialize_game_with_character(self, char_info):
        """캐릭터 정보로 게임 초기화"""
        from modules.new_game import apply_character_to_stats

        # 플레이어 정보 저장
        if 'player_info' not in self.engine.player_data:
            self.engine.player_data['player_info'] = {}
        self.engine.player_data['player_info']['name'] = char_info.get('name', 'Player')
        self.engine.player_data['player_info']['appearance'] = char_info.get('appearance', 'Default')

        # 능력치 업데이트
        final_attributes = apply_character_to_stats(char_info)
        attributes = self.engine.player_data.get('attributes', {})
        for attr, value in final_attributes.items():
            if attr in attributes and isinstance(attributes[attr], dict):
                attributes[attr]['value'] = value

        # 외모 정보 추가
        if 'appearance_data' not in self.engine.player_data:
            self.engine.player_data['appearance_data'] = {}
        self.engine.player_data['appearance_data']['appearance'] = char_info.get('appearance', 'Default')

        # 초기 상태 설정
        resources = self.engine.player_data.get('resources', {})
        if 'hp' in resources and isinstance(resources['hp'], dict):
            resources['hp']['current'] = resources['hp'].get('max', 100)
        if 'mental' in resources and isinstance(resources['mental'], dict):
            resources['mental']['current'] = resources['mental'].get('max', 100)
        if 'stamina' in resources and isinstance(resources['stamina'], dict):
            resources['stamina']['current'] = resources['stamina'].get('max', 50)

        # 초기 크레딧 설정
        wallet = self.engine.player_data.get('wallet', {})
        if isinstance(wallet, dict):
            wallet['credits'] = 500

        # 효소 시스템 초기화 (72시간 제공)
        if self.engine.enzyme_system:
            self.engine.enzyme_system.inject_enzyme(72)

        # 초기 아이템 추가
        if self.engine.player_inventory:
            self.engine.player_inventory.add_item('stimpack', 2)
            self.engine.player_inventory.add_item('repair_kit', 1)

        # 2차 능력치 재계산
        self.engine.recalculate_secondary_stats()

        # 데이터 저장
        self.engine.save_game()

    def _show_loading_window(self):
        """로딩바 창 표시"""
        loading_win = tk.Tk()
        loading_win.title("시스템 초기화")
        loading_win.geometry("400x200")
        loading_win.resizable(False, False)
        loading_win.attributes('-topmost', True)
        loading_win.focus_force()
        loading_win.protocol("WM_DELETE_WINDOW", lambda: None)  # 창 닫기 방지

        tk.Label(loading_win, text="인공용병 생성 중...", font=("Arial", 14)).pack(pady=20)

        progress = ttk.Progressbar(loading_win, orient="horizontal", length=300, mode="determinate")
        progress.pack(pady=10)

        status_label = tk.Label(loading_win, text="신체 수정 중...")
        status_label.pack(pady=5)

        # 로딩 애니메이션 (비동기 처리)
        messages = ["신체 수정 중...", "효소 주입 중...", "신경 연결 중...", "메모리 초기화 중...", "시스템 부팅 중..."]
        progress_counter = [0]  # 클로저에서 변경하기 위해 리스트 사용

        def animate_step():
            try:
                i = progress_counter[0]
                if i <= 100:
                    progress['value'] = i
                    if i % 20 == 0 and i // 20 < len(messages):
                        status_label.config(text=messages[i // 20])
                    progress_counter[0] += 1
                    loading_win.after(50, animate_step)  # 50ms 후 다음 단계 실행
                else:
                    loading_win.destroy()
            except tk.TclError:
                # 창이 이미 닫혔을 경우
                pass

        loading_win.after(100, animate_step)
        loading_win.mainloop()

    def _show_character_creation_window(self):
        """캐릭터 생성 창 표시"""
        char_win = tk.Tk()
        char_win.title("인공용병 생성")
        char_win.geometry("500x600")
        char_win.resizable(False, False)
        char_win.attributes('-topmost', True)
        char_win.focus_force()
        char_win.protocol("WM_DELETE_WINDOW", lambda: None)  # 창 닫기 방지

        # 캐릭터 정보 입력
        char_info = {}

        # 이름 입력
        tk.Label(char_win, text="용병 이름:", font=("Arial", 12)).pack(pady=(20, 5))
        name_entry = tk.Entry(char_win, font=("Arial", 12))
        name_entry.pack(pady=(0, 20))

        # 능력치 분배
        tk.Label(char_win, text="능력치 분배 (총합: 50)", font=("Arial", 12)).pack(pady=(10, 5))

        stats_frame = tk.Frame(char_win)
        stats_frame.pack(pady=10)

        stat_names = {
            'strength': '힘 (STR)',
            'agility': '민첩 (AGI)',
            'intelligence': '지능 (INT)',
            'perception': '인지 (PER)',
            'endurance': '지구력 (END)',
            'charisma': '매력 (CHA)',
            'neural_regen': '신경재생 (NEU)'
        }

        stat_vars = {}
        spinbox_widgets = {}
        for stat, name in stat_names.items():
            frame = tk.Frame(stats_frame)
            frame.pack(fill="x", pady=2)
            tk.Label(frame, text=f"{name}:", width=15, anchor="w").pack(side="left")
            var = tk.IntVar(value=10)
            stat_vars[stat] = var
            spinbox = tk.Spinbox(frame, from_=1, to=20, textvariable=var, width=5)
            spinbox.pack(side="right")
            spinbox_widgets[stat] = spinbox
        
        # 모든 Spinbox에 마우스 휠 이벤트 바인드
        def on_mousewheel(event, stat):
            """마우스 휠 이벤트 핸들러"""
            try:
                current_value = stat_vars[stat].get()
                # event.delta: Windows에서 양수(위로 스크롤) 또는 음수(아래로 스크롤)
                if event.delta > 0:
                    new_value = min(current_value + 1, 20)
                else:
                    new_value = max(current_value - 1, 1)
                stat_vars[stat].set(new_value)
            except (tk.TclError, KeyboardInterrupt):
                pass  # 오류 무시
        
        for stat, spinbox in spinbox_widgets.items():
            spinbox.bind("<MouseWheel>", lambda e, s=stat: on_mousewheel(e, s))

        # 총합 표시
        total_label = tk.Label(char_win, text="총합: 70", font=("Arial", 10))
        total_label.pack(pady=5)

        def update_total():
            try:
                total = sum(var.get() for var in stat_vars.values())
                total_label.config(text=f"총합: {total}")
                if total == 50:
                    total_label.config(fg="green")
                else:
                    total_label.config(fg="red")
            except:
                pass  # 오류 무시

        for var in stat_vars.values():
            var.trace("w", lambda *args: update_total())
        update_total()

        # 외모 선택
        tk.Label(char_win, text="외모 선택:", font=("Arial", 12)).pack(pady=(20, 5))
        appearance_var = tk.StringVar(value="전투형")
        appearance_combo = ttk.Combobox(char_win, textvariable=appearance_var,
                                       values=["전투형", "민첩형", "지능형", "은밀형"])
        appearance_combo.pack(pady=(0, 20))

        def create_character():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("오류", "이름을 입력하세요.")
                return

            total_stats = sum(var.get() for var in stat_vars.values())
            if total_stats != 50:
                messagebox.showerror("오류", "능력치 총합이 50이어야 합니다.")
                return

            char_info.update({
                'name': name,
                'attributes': {stat: var.get() for stat, var in stat_vars.items()},
                'appearance': appearance_var.get()
            })

            char_win.destroy()

        tk.Button(char_win, text="생성 완료", command=create_character, font=("Arial", 12)).pack(pady=20)

        char_win.mainloop()

        return char_info if char_info else None

    def _show_opening_dialogue(self):
        """오프닝 NPC 대화 표시"""
        dialogue_win = tk.Tk()
        dialogue_win.title("용병 사무소")
        dialogue_win.geometry("600x400")
        dialogue_win.resizable(False, False)
        dialogue_win.attributes('-topmost', True)
        dialogue_win.focus_force()
        dialogue_win.protocol("WM_DELETE_WINDOW", lambda: None)  # 창 닫기 방지

        dialogue_text = tk.Text(dialogue_win, wrap="word", state="disabled", font=("Arial", 10))
        dialogue_text.pack(fill="both", expand=True, padx=10, pady=10)

        input_frame = tk.Frame(dialogue_win)
        input_frame.pack(fill="x", padx=10, pady=5)

        input_entry = tk.Entry(input_frame, font=("Arial", 10))
        input_entry.pack(side="left", fill="x", expand=True)

        continue_button = tk.Button(input_frame, text="계속", command=lambda: self._process_dialogue_input(dialogue_win, dialogue_text, input_entry))
        continue_button.pack(side="right", padx=(5, 0))

        # 대화 내용
        self.dialogue_lines = [
            "관리자: ...눈을 떴군. 기억나나? 자네는 인공용병이야.",
            "관리자: 몸 속에 흐르는 K-하이드롤레이즈 효소가 없으면 72시간 내에 죽을 거야.",
            "관리자: 그게 자네를 살아있게 하는 동시에 노예로 만드는 거지.",
            "관리자: 이제부터 자네의 임무는 기업의 명령을 따르는 거야. 알겠나?",
            "[플레이어의 선택: 1. 예  2. 아니오  3. 질문하기]"
        ]

        self.dialogue_index = 0
        self._show_next_dialogue_line(dialogue_text)

        dialogue_win.mainloop()

    def _show_next_dialogue_line(self, text_widget):
        if self.dialogue_index < len(self.dialogue_lines):
            text_widget.config(state="normal")
            text_widget.insert("end", self.dialogue_lines[self.dialogue_index] + "\n\n")
            text_widget.see("end")
            text_widget.config(state="disabled")
            self.dialogue_index += 1

    def _process_dialogue_input(self, window, text_widget, entry):
        if self.dialogue_index < len(self.dialogue_lines):
            self._show_next_dialogue_line(text_widget)
        else:
            choice = entry.get().strip()
            if choice in ['1', '예', 'y', 'yes']:
                text_widget.config(state="normal")
                text_widget.insert("end", "플레이어: 예, 알겠습니다.\n\n")
                text_widget.insert("end", "관리자: 좋군. 이제부터 자네의 모험이 시작된다.\n\n")
                text_widget.see("end")
                text_widget.config(state="disabled")
                window.after(2000, window.destroy)
            elif choice in ['2', '아니오', 'n', 'no']:
                text_widget.config(state="normal")
                text_widget.insert("end", "플레이어: 아니오, 받아들일 수 없습니다.\n\n")
                text_widget.insert("end", "관리자: ...어리석군. 하지만 선택권은 없다.\n\n")
                text_widget.see("end")
                text_widget.config(state="disabled")
                window.after(2000, window.destroy)
            elif choice in ['3', '질문', 'q', 'question']:
                text_widget.config(state="normal")
                text_widget.insert("end", "플레이어: 이게 대체 무슨 상황입니까?\n\n")
                text_widget.insert("end", "관리자: 질문은 나중에 해라. 지금은 행동할 때다.\n\n")
                text_widget.see("end")
                text_widget.config(state="disabled")
                window.after(2000, window.destroy)
            else:
                text_widget.config(state="normal")
                text_widget.insert("end", "관리자: 제대로 답해라.\n\n")
                text_widget.see("end")
                text_widget.config(state="disabled")
            entry.delete(0, "end")

    def _initialize_main_gui(self):
        """메인 GUI 초기화"""
        self.root = tk.Tk()
        self.root.title("SF 일상 시뮬레이션 - GUI 메인")
        self.root.geometry("380x260")
        self.root.attributes('-topmost', True)
        self.root.focus_force()
        self.root.protocol("WM_DELETE_WINDOW", self.on_quit)

        self._create_control_panel()
        self._create_status_window()
        self._create_inventory_window()
        self._create_location_window()
        self._create_dialogue_window()

        self._update_all()

        self.root.mainloop()

    def _create_control_panel(self):
        panel = tk.LabelFrame(self.root, text="메인 메뉴", padx=10, pady=10)
        panel.pack(fill="both", expand=True, padx=10, pady=10)

        btn_frame = tk.Frame(panel)
        btn_frame.pack(fill="both", expand=True)

        tk.Button(btn_frame, text="캐릭터 상태", width=12, command=self._toggle_status_window).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="인벤토리", width=12, command=self._toggle_inventory_window).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="위치/이동", width=12, command=self._toggle_location_window).grid(row=0, column=2, padx=5, pady=5)
        tk.Button(btn_frame, text="대화", width=12, command=self._toggle_dialogue_window).grid(row=1, column=0, padx=5, pady=5)

        tk.Button(btn_frame, text="저장", width=12, command=self._save_game).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="불러오기", width=12, command=self._load_game).grid(row=1, column=2, padx=5, pady=5)
        tk.Button(btn_frame, text="설정", width=12, command=self._open_settings).grid(row=2, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="종료", width=12, command=self.on_quit).grid(row=2, column=2, padx=5, pady=5)

        self.info_label = tk.Label(panel, text="하단 버튼으로 서브 창을 관리하세요.", anchor="w")
        self.info_label.pack(fill="x", pady=(5, 0))

    def _maximize_secondary(self, window):
        if window and window.winfo_exists():
            window.deiconify()
            window.lift()

    def _hide_secondary(self, window):
        if window and window.winfo_exists():
            window.withdraw()

    def _toggle_status_window(self):
        if self.status_win and self.status_win.winfo_exists() and self.status_win.state() != "withdrawn":
            self._hide_secondary(self.status_win)
        else:
            self._maximize_secondary(self.status_win or self._create_status_window())

    def _toggle_inventory_window(self):
        if self.inv_win and self.inv_win.winfo_exists() and self.inv_win.state() != "withdrawn":
            self._hide_secondary(self.inv_win)
        else:
            self._maximize_secondary(self.inv_win or self._create_inventory_window())

    def _toggle_location_window(self):
        if self.location_win and self.location_win.winfo_exists() and self.location_win.state() != "withdrawn":
            self._hide_secondary(self.location_win)
        else:
            self._maximize_secondary(self.location_win or self._create_location_window())

    def _toggle_dialogue_window(self):
        if self.dialogue_win and self.dialogue_win.winfo_exists() and self.dialogue_win.state() != "withdrawn":
            self._hide_secondary(self.dialogue_win)
        else:
            self._maximize_secondary(self.dialogue_win or self._create_dialogue_window())

    def _open_settings(self):
        messagebox.showinfo("설정", "설정 기능은 현재 준비 중입니다. 곧 추가 예정입니다.")

    def _save_game(self):
        try:
            self.engine.save_game()
            self._add_log("[시스템] 게임 저장 완료")
            messagebox.showinfo("저장", "게임이 저장되었습니다.")
        except Exception as e:
            messagebox.showerror("저장 오류", f"게임 저장에 실패했습니다: {e}")

    def _load_game(self):
        try:
            from engine import GameEngine
            self.engine = GameEngine()
            self._add_log("[시스템] 저장된 게임 로드 완료")
            self._update_all()
            messagebox.showinfo("불러오기", "저장된 게임을 불러왔습니다.")
        except Exception as e:
            messagebox.showerror("불러오기 오류", f"저장된 게임을 불러올 수 없습니다: {e}")

    def _create_status_window(self):
        self.status_win = tk.Toplevel(self.root)
        self.status_win.title("캐릭터 상태")
        self.status_win.geometry("340x320")
        self.status_win.attributes('-topmost', True)
        self.status_win.protocol("WM_DELETE_WINDOW", self._status_window_close)
        self.status_text = tk.Text(self.status_win, width=42, height=18, wrap="word", state="disabled")
        self.status_text.pack(padx=6, pady=6, fill="both", expand=True)
        return self.status_win

    def _status_window_close(self):
        self._hide_secondary(self.status_win)

    def _create_inventory_window(self):
        self.inv_win = tk.Toplevel(self.root)
        self.inv_win.title("인벤토리")
        self.inv_win.geometry("340x320")
        self.inv_win.attributes('-topmost', True)
        self.inv_win.protocol("WM_DELETE_WINDOW", self._inventory_window_close)

        self.inv_list = tk.Listbox(self.inv_win, width=50, height=13)
        self.inv_list.pack(padx=6, pady=(6, 0), fill="both", expand=False)

        button_frame = tk.Frame(self.inv_win)
        button_frame.pack(padx=6, pady=6, fill="x")

        self.use_button = tk.Button(button_frame, text="사용(1개)", command=self._use_selected_item)
        self.use_button.pack(side="left", padx=4)

        self.drop_button = tk.Button(button_frame, text="버리기(1개)", command=self._drop_selected_item)
        self.drop_button.pack(side="left", padx=4)

        self.refresh_inv_button = tk.Button(button_frame, text="새로고침", command=self._update_inventory)
        self.refresh_inv_button.pack(side="right", padx=4)

        self.inv_win.protocol("WM_DELETE_WINDOW", self._inventory_window_close)

    def _inventory_window_close(self):
        self._hide_secondary(self.inv_win)

    def _create_location_window(self):
        self.location_win = tk.Toplevel(self.root)
        self.location_win.title("위치 및 이동")
        self.location_win.geometry("340x320")
        self.location_win.attributes('-topmost', True)

        self.current_location_label = tk.Label(self.location_win, text="현재 위치: --", font=(None, 10, "bold"))
        self.current_location_label.pack(padx=6, pady=(6, 0), anchor="w")

        self.dest_list = tk.Listbox(self.location_win, width=50, height=12)
        self.dest_list.pack(padx=6, pady=(4, 0), fill="both", expand=False)

        loc_btn_frame = tk.Frame(self.location_win)
        loc_btn_frame.pack(padx=6, pady=6, fill="x")

        self.travel_button = tk.Button(loc_btn_frame, text="이동", command=self._travel_to_selected)
        self.travel_button.pack(side="left", padx=4)

        self.location_info_button = tk.Button(loc_btn_frame, text="상세정보", command=self._show_location_info)
        self.location_info_button.pack(side="left", padx=4)

        self.refresh_loc_button = tk.Button(loc_btn_frame, text="새로고침", command=self._update_location)
        self.refresh_loc_button.pack(side="right", padx=4)

        self.location_win.protocol("WM_DELETE_WINDOW", self._location_window_close)

    def _location_window_close(self):
        self._hide_secondary(self.location_win)

    def _create_dialogue_window(self):
        self.dialogue_win = tk.Toplevel(self.root)
        self.dialogue_win.title("대화")
        self.dialogue_win.geometry("500x260")
        self.dialogue_win.attributes('-topmost', True)

        self.dialogue_text = tk.Text(self.dialogue_win, width=64, height=13, wrap="word", state="disabled")
        self.dialogue_text.pack(padx=6, pady=(6, 0), fill="both", expand=True)

        dialogue_ctrl_frame = tk.Frame(self.dialogue_win)
        dialogue_ctrl_frame.pack(padx=6, pady=6, fill="x")

        self.dialogue_entry = tk.Entry(dialogue_ctrl_frame)
        self.dialogue_entry.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.dialogue_send_button = tk.Button(dialogue_ctrl_frame, text="보내기", command=self._append_dialogue_from_entry)
        self.dialogue_send_button.pack(side="right")

        self.dialogue_win.protocol("WM_DELETE_WINDOW", self._dialogue_window_close)
        self._add_log("[시스템] 대화 창이 활성화되었습니다.")
        return self.dialogue_win

    def _dialogue_window_close(self):
        self._hide_secondary(self.dialogue_win)

    def _append_dialogue_from_entry(self):
        text = self.dialogue_entry.get().strip()
        if not text:
            return
        self._add_log(f"[플레이어] {text}")
        self.dialogue_entry.delete(0, "end")

    def _append_log_from_entry(self):
        text = self.log_entry.get().strip()
        if not text:
            return
        self._add_log(f"[플레이어] {text}")
        self.log_entry.delete(0, "end")

    def _add_log(self, message):
        self.log_messages.append(message)
        if len(self.log_messages) > 500:
            self.log_messages = self.log_messages[-500:]
        if hasattr(self, 'dialogue_text') and self.dialogue_text and self.dialogue_text.winfo_exists():
            self.dialogue_text.config(state="normal")
            self.dialogue_text.insert("end", message + "\n")
            self.dialogue_text.see("end")
            self.dialogue_text.config(state="disabled")

    def _get_selected_inventory_item(self):
        selection = self.inv_list.curselection()
        if not selection:
            return None
        item_line = self.inv_list.get(selection[0])
        item_id = item_line.split(" [")[0].strip()
        return item_id

    def _use_selected_item(self):
        item_id = self._get_selected_inventory_item()
        if not item_id:
            messagebox.showinfo("알림", "먼저 아이템을 선택하세요.")
            return

        if not self.engine.player_inventory.has_item(item_id):
            self._add_log(f"[오류] '{item_id}' 아이템이 없습니다.")
            self._update_inventory()
            return

        item_data = self.engine.player_inventory.items_data.get(item_id, {})
        effect = item_data.get("effect", {})

        if not self.engine.player_inventory.remove_item(item_id):
            self._add_log(f"[오류] '{item_id}' 아이템을 사용할 수 없습니다.")
            self._update_inventory()
            return

        self._apply_item_effect(effect, item_data)
        self._add_log(f"[행동] 사용: {item_data.get('name', item_id)}")
        self._update_inventory()
        self._update_status()

    def _drop_selected_item(self):
        item_id = self._get_selected_inventory_item()
        if not item_id:
            messagebox.showinfo("알림", "먼저 아이템을 선택하세요.")
            return

        if self.engine.player_inventory.remove_item(item_id):
            self._add_log(f"[행동] 아이템 제거: {item_id}")
            self._update_inventory()
        else:
            self._add_log(f"[오류] '{item_id}' 아이템을 제거할 수 없습니다.")

    def _apply_item_effect(self, effect, item_data):
        if not isinstance(effect, dict) or not effect:
            self._add_log(f"[시스템] '{item_data.get('name', '알 수 없음')}'은(는) 사용 효과가 없습니다.")
            return

        for key, value in effect.items():
            if key in self.engine.player_data.get('resources', {}):
                self.engine.update_resource(key, value)
                self._add_log(f"[효과] {key} {value:+} 적용되었습니다.")
            elif key in self.engine.player_data.get('attributes', {}):
                self.engine.update_primary_attribute(key, value)
                self._add_log(f"[효과] {key} {value:+} 적용되었습니다.")
            else:
                self._add_log(f"[경고] 미확인 효과: {key} -> {value}")

    def _update_status(self):
        resources = self.engine.player_data.get('resources', {})
        attributes = self.engine.player_data.get('attributes', {})
        secondary = self.engine.player_data.get('secondary_stats', {})
        wallet = self.engine.player_data.get('wallet', {})
        current_location = self.engine.get_current_location() or 'Unknown'

        lines = []
        lines.append(f"위치: {current_location}")
        lines.append("\n[리소스]")
        for k, v in resources.items():
            if isinstance(v, dict):
                lines.append(f" - {v.get('name', k)}: {int(v.get('current',0))}/{int(v.get('max',0))}")

        lines.append("\n[속성]")
        for k, v in attributes.items():
            if isinstance(v, dict):
                lines.append(f" - {v.get('name', k)}: {v.get('value', 0)}")

        if secondary:
            lines.append("\n[2차 능력치]")
            for k, v in secondary.items():
                if isinstance(v, dict):
                    lines.append(f" - {v.get('name', k)}: {v.get('value', 0)}")

        lines.append(f"\n[크레딧] {wallet.get('credits', 0)} cr")
        if self.engine.enzyme_system:
            lines.append(f"[효소 안정도] {self.engine.enzyme_system.get_stability_percentage():.1f}%")

        self.status_text.config(state="normal")
        self.status_text.delete("1.0", "end")
        self.status_text.insert("end", "\n".join(lines))
        self.status_text.config(state="disabled")

    def _update_inventory(self):
        self.inv_list.delete(0, "end")
        inventory = self.engine.player_inventory
        for item_id, count in inventory.items.items():
            item_name = inventory.items_data.get(item_id, {}).get('name', item_id)
            self.inv_list.insert("end", f"{item_id} [{item_name}] x{count}")

        self.inv_list.insert("end", "")
        self.inv_list.insert("end", f"무게: {inventory.get_total_weight():.1f}/{inventory.max_weight}")
        self.inv_list.insert("end", f"총 가치: {inventory.get_total_value()} cr")

    def _update_location(self):
        current = self.engine.get_current_location() or 'Unknown'
        self.current_location_label.config(text=f"현재 위치: {current}")

        destinations = self.engine.travel_manager.get_available_destinations(current)
        self.dest_list.delete(0, "end")

        if not destinations:
            self.dest_list.insert("end", "이동 가능한 장소가 없습니다.")
            return

        for dest_id in destinations:
            dest_info = self.engine.travel_manager.get_location_info(dest_id)
            if not dest_info:
                continue
            displays = f"{dest_id} [{dest_info.get('name','Unknown')}] (위험도 {dest_info.get('danger_level',0)})"
            self.dest_list.insert("end", displays)

    def _travel_to_selected(self):
        selection = self.dest_list.curselection()
        if not selection:
            messagebox.showinfo("알림", "이동할 목적지를 선택하세요.")
            return

        target_line = self.dest_list.get(selection[0])
        destination_id = target_line.split()[0]

        if destination_id == "이동" or not destination_id:
            return

        self._add_log(f"[이동 시도] {destination_id}로 이동을 시도합니다.")
        
        # 디버깅: 현재 능력치 확인
        attrs = self.engine.player_data.get('attributes', {})
        self._add_log(f"[디버깅] 현재 능력치: agility={attrs.get('agility', {}).get('value', 'N/A')}, endurance={attrs.get('endurance', {}).get('value', 'N/A')}")
        
        success = self.engine.travel_to(destination_id)
        if success:
            self._add_log(f"[이동 성공] {destination_id} 목적지로 이동했습니다.")
        else:
            self._add_log(f"[이동 실패] {destination_id} 이동에 실패했습니다.")

        self._update_location()
        self._update_status()

    def _show_location_info(self):
        selection = self.dest_list.curselection()
        if not selection:
            messagebox.showinfo("알림", "확인할 위치를 선택하세요.")
            return

        target_line = self.dest_list.get(selection[0])
        destination_id = target_line.split()[0]
        info = self.engine.travel_manager.get_location_info(destination_id)
        if not info:
            messagebox.showwarning("경고", "장소 정보를 확인할 수 없습니다.")
            return

        details = [f"이름: {info.get('name', 'Unknown')}", f"지역: {info.get('region', 'Unknown')}", f"위험도: {info.get('danger_level', '?')}", f"설명: {info.get('description', '')}"]
        messagebox.showinfo("위치 정보", "\n".join(details))

    def _update_all(self):
        self._update_status()
        self._update_inventory()
        self._update_location()
        self.root.after(2000, self._update_all)

    def on_quit(self):
        answer = messagebox.askyesno("종료 확인", "게임을 저장하고 종료하시겠습니까?")
        if answer:
            try:
                self.engine.save_game()
                self._add_log("[시스템] 게임이 저장되었습니다 to data/stats.json")
            except Exception:
                pass
            self.root.destroy()


def launch_gui_with_engine(engine=None, is_new_game=None, slot_name=None):
    """deprecated: use LaunchingMenuGUI and GameGUI directly"""
    pass

