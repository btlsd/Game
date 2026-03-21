"""GUI 기반 대시보드 모듈 (Tkinter)"""

import tkinter as tk
from tkinter import ttk, messagebox


class GameGUI:
    def __init__(self, engine):
        self.engine = engine
        self.root = tk.Tk()
        self.root.title("SF 일상 시뮬레이션 - GUI 모드")
        self.root.geometry("320x180")
        self.root.protocol("WM_DELETE_WINDOW", self.on_quit)

        self.log_messages = []

        self._create_status_window()
        self._create_inventory_window()
        self._create_location_window()
        self._create_log_window()

        self._update_all()

        self.root.mainloop()

    def _create_status_window(self):
        self.status_win = tk.Toplevel(self.root)
        self.status_win.title("캐릭터 상태")
        self.status_win.geometry("340x320")
        self.status_text = tk.Text(self.status_win, width=42, height=18, wrap="word", state="disabled")
        self.status_text.pack(padx=6, pady=6, fill="both", expand=True)

    def _create_inventory_window(self):
        self.inv_win = tk.Toplevel(self.root)
        self.inv_win.title("인벤토리")
        self.inv_win.geometry("340x320")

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

    def _create_location_window(self):
        self.location_win = tk.Toplevel(self.root)
        self.location_win.title("위치 및 이동")
        self.location_win.geometry("340x320")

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

    def _create_log_window(self):
        self.log_win = tk.Toplevel(self.root)
        self.log_win.title("게임 로그 / 대화")
        self.log_win.geometry("500x260")

        self.log_text = tk.Text(self.log_win, width=64, height=13, wrap="word", state="disabled")
        self.log_text.pack(padx=6, pady=(6, 0), fill="both", expand=True)

        log_ctrl_frame = tk.Frame(self.log_win)
        log_ctrl_frame.pack(padx=6, pady=6, fill="x")

        self.log_entry = tk.Entry(log_ctrl_frame)
        self.log_entry.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.log_send_button = tk.Button(log_ctrl_frame, text="추가", command=self._append_log_from_entry)
        self.log_send_button.pack(side="right")

        self._add_log("[시스템] GUI 모드가 활성화되었습니다. 윈도우를 자유롭게 이동하세요.")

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
        self.log_text.config(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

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

        success = self.engine.travel_to(destination_id)
        if success:
            self._add_log(f"[이동] {destination_id} 목적지로 이동했습니다.")
        else:
            self._add_log(f"[실패] {destination_id} 이동에 실패했습니다.")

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


def launch_gui_with_engine(engine):
    try:
        GameGUI(engine)
    except Exception as ex:
        print(f"GUI 실행 중 오류가 발생했습니다: {ex}")
        import traceback
        traceback.print_exc()

