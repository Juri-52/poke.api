import csv
import tkinter as tk
from collections import Counter
from pathlib import Path
from tkinter import ttk

import requests

from game import Battle
from kinou_1.calculate_status import calculate_hp, calculate_status
from pokemon import Pokemon
from pokemon_api import get_pokemon_status, get_pokemon_types


CSV_PATH = Path(__file__).with_name("names.csv")
FIELD_SPECS = (
	("level", "レベル", 0, 100, 50),
	("hp_iv", "HP 個体値", 0, 31, 31),
	("hp_ev", "HP 努力値", 0, 252, 0),
	("attack_iv", "攻撃 個体値", 0, 31, 31),
	("attack_ev", "攻撃 努力値", 0, 252, 0),
)
BATTLE_FIELD_SPECS = (
	("level", "レベル", 1, 100, 50),
	("hp_iv", "HP個体値", 0, 31, 31),
	("hp_ev", "HP努力値", 0, 252, 0),
	("attack_iv", "攻撃個体値", 0, 31, 31),
	("attack_ev", "攻撃努力値", 0, 252, 0),
)


def load_pokemon_forms(csv_path):
	pokemon_forms = {}
	with open(csv_path, "r", encoding="utf-8-sig", newline="") as csv_file:
		for row in csv.DictReader(csv_file):
			pokemon_forms.setdefault(row["japanese_name"], []).append(
				(row["form"] or "", row["api_name"])
			)
	return pokemon_forms


class PokemonCalculator:
	def __init__(self, root):
		self.root = root
		self.root.title("ポケモン実数値計算")
		self.root.geometry("1500x800")
		self.root.minsize(680, 640)
		self.root.configure(bg="#f1f5f2")

		self.pokemon_forms = load_pokemon_forms(CSV_PATH)
		self.pokemon_names = list(self.pokemon_forms)
		self.field_vars = {
			field_name: tk.StringVar(value=str(default))
			for field_name, _, _, _, default in FIELD_SPECS
		}
		self.nature_var = tk.IntVar(value=0)
		self.form_api_names = {}

		self._configure_styles()
		self._build_layout()

	def _configure_styles(self):
		style = ttk.Style(self.root)
		style.theme_use("clam")
		style.configure("TFrame", background="#f1f5f2")
		style.configure("Panel.TFrame", background="#ffffff")
		style.configure("TLabel", background="#f1f5f2", foreground="#20342d")
		style.configure("Panel.TLabel", background="#ffffff", foreground="#20342d")
		style.configure("Title.TLabel", font=("Yu Gothic UI", 20, "bold"), foreground="#173d31")
		style.configure("Muted.TLabel", foreground="#64756d")
		style.configure("Panel.TLabelframe", background="#ffffff", bordercolor="#d8e2dc")
		style.configure("Panel.TLabelframe.Label", background="#ffffff", foreground="#315b49")
		style.configure("TEntry", padding=7)
		style.configure("TCombobox", padding=7)
		style.configure("TButton", padding=(9, 6))
		style.configure("Accent.TButton", background="#247252", foreground="#ffffff", padding=(16, 9))
		style.map("Accent.TButton", background=[("active", "#1c5e42")])

	def _build_layout(self):
		notebook = ttk.Notebook(self.root)
		notebook.pack(fill="both", expand=True)

		calculator_tab = ttk.Frame(notebook)
		battle_tab = ttk.Frame(notebook)
		notebook.add(calculator_tab, text="実数値計算")
		notebook.add(battle_tab, text="対戦")
		self._build_calculator_tab(calculator_tab)
		self._build_battle_tab(battle_tab)

	def _build_calculator_tab(self, tab):
		content = ttk.Frame(tab, padding=24)
		content.pack(fill="both", expand=True)

		ttk.Label(content, text="ポケモン実数値計算", style="Title.TLabel").pack(anchor="w")
		ttk.Label(
			content,
			text="フォームと育成値を指定して、HP・攻撃の実数値を計算します。",
			style="Muted.TLabel",
		).pack(anchor="w", pady=(4, 18))

		selection = ttk.LabelFrame(content, text="ポケモン", style="Panel.TLabelframe", padding=14)
		selection.pack(fill="x", pady=(0, 14))
		selection.columnconfigure(1, weight=1)

		ttk.Label(selection, text="名前", style="Panel.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 12))
		self.pokemon_var = tk.StringVar()
		self.pokemon_combo = ttk.Combobox(
			selection,
			textvariable=self.pokemon_var,
			values=list(self.pokemon_forms),
			state="normal",
		)
		self.pokemon_combo.grid(row=0, column=1, sticky="ew", padx=(0, 18))
		self.pokemon_combo.bind("<<ComboboxSelected>>", self._on_calculator_name_selected)
		self.pokemon_combo.bind("<KeyRelease>", self._on_calculator_name_key)

		ttk.Label(selection, text="フォーム", style="Panel.TLabel").grid(row=0, column=2, sticky="w", padx=(0, 12))
		self.form_var = tk.StringVar()
		self.form_combo = ttk.Combobox(selection, textvariable=self.form_var, state="readonly", width=24)
		self.form_combo.grid(row=0, column=3, sticky="ew")
		selection.columnconfigure(3, weight=1)

		if self.pokemon_forms:
			self.pokemon_combo.current(0)
			self._update_forms()

		stats = ttk.LabelFrame(content, text="育成値", style="Panel.TLabelframe", padding=14)
		stats.pack(fill="x", pady=(0, 14))
		stats.columnconfigure((0, 1), weight=1, uniform="fields")

		for index, (field_name, label, minimum, maximum, _) in enumerate(FIELD_SPECS):
			field = ttk.Frame(stats, style="Panel.TFrame", padding=(4, 6))
			field.grid(row=index // 2, column=index % 2, sticky="ew", padx=6, pady=4)
			ttk.Label(field, text=label, style="Panel.TLabel").grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))
			entry = ttk.Entry(field, textvariable=self.field_vars[field_name], width=10, justify="center")
			entry.grid(row=1, column=0, sticky="ew")
			ttk.Button(field, text="0", command=lambda key=field_name, value=minimum: self._set_value(key, value)).grid(row=1, column=1, padx=(6, 3))
			ttk.Button(field, text="最大", command=lambda key=field_name, value=maximum: self._set_value(key, value)).grid(row=1, column=2, padx=(3, 0))
			field.columnconfigure(0, weight=1)

		nature = ttk.LabelFrame(content, text="性格補正（攻撃）", style="Panel.TLabelframe", padding=14)
		nature.pack(fill="x", pady=(0, 14))
		for value, label in ((1, "上昇 1.1倍"), (0, "補正なし 1.0倍"), (-1, "下降 0.9倍")):
			ttk.Radiobutton(nature, text=label, variable=self.nature_var, value=value).pack(side="left", padx=(0, 20))

		actions = ttk.Frame(content)
		actions.pack(fill="x")
		ttk.Button(actions, text="計算する", style="Accent.TButton", command=self._calculate).pack(side="right")

		self.message_var = tk.StringVar(value="")
		ttk.Label(content, textvariable=self.message_var, foreground="#a33a32", wraplength=680).pack(anchor="w", pady=(8, 0))

		result = ttk.LabelFrame(content, text="計算結果", style="Panel.TLabelframe", padding=16)
		result.pack(fill="x", pady=(14, 0))
		self.hp_result = tk.StringVar(value="--")
		self.attack_result = tk.StringVar(value="--")
		ttk.Label(result, text="HP", style="Muted.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 8))
		ttk.Label(result, textvariable=self.hp_result, style="Panel.TLabel", font=("Yu Gothic UI", 18, "bold")).grid(row=0, column=1, sticky="w", padx=(0, 32))
		ttk.Label(result, text="攻撃", style="Muted.TLabel").grid(row=0, column=2, sticky="w", padx=(0, 8))
		ttk.Label(result, textvariable=self.attack_result, style="Panel.TLabel", font=("Yu Gothic UI", 18, "bold")).grid(row=0, column=3, sticky="w")

	def _build_battle_tab(self, tab):
		self.battle_setup = ttk.Frame(tab, padding=24)
		self.battle_setup.pack(fill="both", expand=True)
		ttk.Label(self.battle_setup, text="対戦準備", style="Title.TLabel").pack(anchor="w")
		ttk.Label(
			self.battle_setup,
			text="対戦する2匹を選択",
			style="Muted.TLabel",
		).pack(anchor="w", pady=(4, 18))

		selections = ttk.Frame(self.battle_setup)
		selections.pack(fill="x")
		selections.columnconfigure((0, 1), weight=1, uniform="players")
		self.battle_pokemon_vars = {}
		self.battle_form_vars = {}
		self.battle_pokemon_combos = {}
		self.battle_form_combos = {}
		self.battle_form_api_names = {"player": {}, "enemy": {}}
		self.battle_stat_vars = {}
		self.battle_nature_vars = {}

		for column, (side, title) in enumerate((("player", "自分"), ("enemy", "対戦相手"))):
			panel = ttk.LabelFrame(
				selections,
				text=title,
				style="Panel.TLabelframe",
				padding=14,
			)
			panel.grid(row=0, column=column, sticky="nsew", padx=(0, 8) if column == 0 else (8, 0))
			panel.columnconfigure(1, weight=1)
			ttk.Label(panel, text="ポケモン", style="Panel.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 10))
			ttk.Label(panel, text="フォーム", style="Panel.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 10))

			pokemon_var = tk.StringVar()
			form_var = tk.StringVar()
			pokemon_combo = ttk.Combobox(
				panel,
				textvariable=pokemon_var,
				values=self.pokemon_names,
				state="normal",
			)
			form_combo = ttk.Combobox(panel, textvariable=form_var, state="readonly")
			pokemon_combo.grid(row=0, column=1, sticky="ew", pady=(0, 10))
			form_combo.grid(row=1, column=1, sticky="ew")
			self.battle_stat_vars[side] = {}
			for row_index, (field_name, label, minimum, maximum, default) in enumerate(BATTLE_FIELD_SPECS, start=2):
				value_var = tk.StringVar(value=str(default))
				self.battle_stat_vars[side][field_name] = value_var
				ttk.Label(panel, text=label, style="Panel.TLabel").grid(row=row_index, column=0, sticky="w", padx=(0, 8), pady=(10, 0))
				entry = ttk.Entry(panel, textvariable=value_var, width=7, justify="center")
				entry.grid(row=row_index, column=1, sticky="ew", pady=(10, 0))
				minimum_label = "1" if field_name == "level" else "0"
				ttk.Button(
					panel,
					text=minimum_label,
					command=lambda selected_side=side, key=field_name, value=minimum: self._set_battle_value(selected_side, key, value),
				).grid(row=row_index, column=2, padx=(6, 3), pady=(10, 0))
				ttk.Button(
					panel,
					text="最大",
					command=lambda selected_side=side, key=field_name, value=maximum: self._set_battle_value(selected_side, key, value),
				).grid(row=row_index, column=3, padx=(3, 0), pady=(10, 0))
			nature_row = 2 + len(BATTLE_FIELD_SPECS)
			ttk.Label(panel, text="性格補正（攻撃）", style="Panel.TLabel").grid(row=nature_row, column=0, sticky="w", padx=(0, 8), pady=(12, 0))
			nature_var = tk.IntVar(value=0)
			self.battle_nature_vars[side] = nature_var
			nature_options = ttk.Frame(panel, style="Panel.TFrame")
			nature_options.grid(row=nature_row, column=1, columnspan=3, sticky="w", pady=(12, 0))
			for nature_value, nature_label in ((1, "上昇 1.1倍"), (0, "補正なし"), (-1, "下降 0.9倍")):
				ttk.Radiobutton(
					nature_options,
					text=nature_label,
					variable=nature_var,
					value=nature_value,
				).pack(side="left", padx=(0, 8))
			pokemon_combo.bind(
				"<<ComboboxSelected>>",
				lambda _event, selected_side=side: self._on_battle_name_selected(selected_side),
			)
			pokemon_combo.bind(
				"<KeyRelease>",
				lambda event, selected_side=side: self._on_battle_name_key(selected_side, event),
			)
			self.battle_pokemon_vars[side] = pokemon_var
			self.battle_form_vars[side] = form_var
			self.battle_pokemon_combos[side] = pokemon_combo
			self.battle_form_combos[side] = form_combo

		self.battle_setup_message = tk.StringVar(value="")
		ttk.Label(
			self.battle_setup,
			textvariable=self.battle_setup_message,
			foreground="#a33a32",
			wraplength=680,
		).pack(anchor="w", pady=(12, 0))
		self.start_battle_button = ttk.Button(
			self.battle_setup,
			text="対戦開始",
			style="Accent.TButton",
			command=self._start_battle,
			state="disabled",
		)
		self.start_battle_button.pack(anchor="e", pady=(14, 0))

		self.battle_arena = ttk.Frame(tab, padding=24)
		self.battle = None
		self.battle_max_hp = {}
		self.battle_turn_count = 0
		self._build_battle_arena()

	def _build_battle_arena(self):
		ttk.Label(self.battle_arena, text="バトル", style="Title.TLabel").pack(anchor="w")
		fighters = ttk.Frame(self.battle_arena)
		fighters.pack(fill="x", pady=(18, 12))
		fighters.columnconfigure((0, 2), weight=1, uniform="fighters")
		self.battle_name_vars = {}
		self.battle_type_vars = {}
		self.battle_hp_vars = {}
		self.battle_hp_bars = {}

		for column, (side, title) in enumerate((("player", "自分"), ("enemy", "対戦相手"))):
			fighter = ttk.LabelFrame(
				fighters,
				text=title,
				style="Panel.TLabelframe",
				padding=16,
			)
			grid_column = 0 if column == 0 else 2
			fighter.grid(row=0, column=grid_column, sticky="nsew")
			fighter.columnconfigure(0, weight=1)
			name_var = tk.StringVar(value="")
			type_var = tk.StringVar(value="")
			hp_var = tk.StringVar(value="")
			ttk.Label(fighter, textvariable=name_var, style="Panel.TLabel", font=("Yu Gothic UI", 14, "bold")).grid(row=0, column=0, sticky="w")
			ttk.Label(fighter, textvariable=type_var, style="Muted.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 12))
			hp_bar = ttk.Progressbar(fighter, maximum=1, value=1, mode="determinate")
			hp_bar.grid(row=2, column=0, sticky="ew")
			ttk.Label(fighter, textvariable=hp_var, style="Panel.TLabel").grid(row=3, column=0, sticky="w", pady=(6, 0))
			self.battle_name_vars[side] = name_var
			self.battle_type_vars[side] = type_var
			self.battle_hp_vars[side] = hp_var
			self.battle_hp_bars[side] = hp_bar

		ttk.Label(fighters, text="VS", style="Title.TLabel").grid(row=0, column=1, padx=16)
		self.battle_message = tk.StringVar(value="対戦相手を待っています")
		ttk.Label(
			self.battle_arena,
			textvariable=self.battle_message,
			style="Muted.TLabel",
			wraplength=700,
		).pack(fill="x", pady=(8, 16))
		controls = ttk.Frame(self.battle_arena)
		controls.pack(fill="x")
		self.next_turn_button = ttk.Button(
			controls,
			text="次のターン",
			style="Accent.TButton",
			command=self._play_turn,
			state="disabled",
		)
		self.next_turn_button.pack(side="right")
		self.battle_setup_button = ttk.Button(
			controls,
			text="選択に戻る",
			command=self._return_to_battle_setup,
		)
		self.battle_setup_button.pack(side="left")

	def _update_battle_forms(self, side):
		pokemon_name = self.battle_pokemon_vars[side].get()
		records = self.pokemon_forms.get(pokemon_name, [])
		labels = [form or "通常のすがた" for form, _ in records]
		counts = Counter(labels)
		form_api_names = {
			f"{label} [{api_name}]" if counts[label] > 1 else label: api_name
			for label, (_, api_name) in zip(labels, records)
		}
		form_labels = list(form_api_names)
		self.battle_form_api_names[side] = form_api_names
		self.battle_form_combos[side].configure(values=form_labels)
		if form_labels:
			self.battle_form_combos[side].current(0)
		else:
			self.battle_form_vars[side].set("")
		self._update_battle_start_state()

	def _filter_pokemon_options(self, combo, pokemon_var, event=None):
		if event and event.keysym in {
			"Up", "Down", "Left", "Right", "Home", "End", "Return", "Escape", "Tab", "F4",
			"Shift_L", "Control_L", "Alt_L",
		}:
			return False
		query = pokemon_var.get().strip().casefold()
		matches = [
			name for name in self.pokemon_names
			if not query or query in name.casefold()
		]
		combo.configure(values=matches)
		return True

	def _on_calculator_name_key(self, event):
		if self._filter_pokemon_options(self.pokemon_combo, self.pokemon_var, event):
			self._update_forms()

	def _on_calculator_name_selected(self, _event=None):
		self.pokemon_combo.configure(values=self.pokemon_names)
		self._update_forms()

	def _on_battle_name_key(self, side, event):
		if self._filter_pokemon_options(
			self.battle_pokemon_combos[side],
			self.battle_pokemon_vars[side],
			event,
		):
			self._update_battle_forms(side)

	def _on_battle_name_selected(self, side):
		self.battle_pokemon_combos[side].configure(values=self.pokemon_names)
		self._update_battle_forms(side)

	def _set_battle_value(self, side, field_name, value):
		self.battle_stat_vars[side][field_name].set(str(value))

	def _update_battle_start_state(self):
		both_selected = all(
			self.battle_form_api_names[side].get(self.battle_form_vars[side].get())
			for side in ("player", "enemy")
		)
		self.start_battle_button.configure(state="normal" if both_selected else "disabled")

	def _start_battle(self):
		self.start_battle_button.configure(state="disabled")
		self.battle_setup_message.set("対戦データを取得しています...")
		self.root.update_idletasks()
		try:
			fighters = {}
			stat_values = {}
			for side in ("player", "enemy"):
				side_label = "自分" if side == "player" else "対戦相手"
				stat_values[side] = {}
				for field_name, label, minimum, maximum, _ in BATTLE_FIELD_SPECS:
					value = int(self.battle_stat_vars[side][field_name].get())
					if not minimum <= value <= maximum:
						raise ValueError(f"{side_label}の{label}は{minimum}から{maximum}の範囲で入力してください。")
					stat_values[side][field_name] = value

			for side in ("player", "enemy"):
				api_name = self.battle_form_api_names[side][self.battle_form_vars[side].get()]
				base_stats = get_pokemon_status(api_name)
				first_type, second_type = get_pokemon_types(api_name)
				if not base_stats:
					raise ValueError(f"{self.battle_pokemon_vars[side].get()}の種族値を取得できませんでした。")
				base_hp, base_attack = base_stats
				values = stat_values[side]
				hp = calculate_hp(
					base_hp,
					level=values["level"],
					iv=values["hp_iv"],
					ev=values["hp_ev"],
				)
				attack = calculate_status(
					base_attack,
					level=values["level"],
					iv=values["attack_iv"],
					ev=values["attack_ev"],
					nature=self.battle_nature_vars[side].get(),
				)
				form = self.battle_form_vars[side].get()
				name = f"{self.battle_pokemon_vars[side].get()}（{form}）"
				fighters[side] = Pokemon(name, hp, attack, first_type, second_type)

			self.battle = Battle(fighters["player"], fighters["enemy"])
			self.battle_max_hp = {
				side: fighter.hp for side, fighter in fighters.items()
			}
			self.battle_turn_count = 0
			self._update_battle_display()
			self.battle_message.set("対戦開始！")
			self.next_turn_button.configure(state="normal")
			self.battle_setup.pack_forget()
			self.battle_arena.pack(fill="both", expand=True)
		except requests.RequestException as error:
			self.battle_setup_message.set(f"PokeAPIから対戦データを取得できませんでした: {error}")
			self._update_battle_start_state()
		except ValueError as error:
			self.battle_setup_message.set(str(error))
			self._update_battle_start_state()

	def _update_battle_display(self):
		for side, fighter in (("player", self.battle.player), ("enemy", self.battle.enemy)):
			maximum_hp = self.battle_max_hp.get(side, fighter.hp)
			self.battle_name_vars[side].set(fighter.name)
			types = [fighter.type_1, fighter.type_2]
			self.battle_type_vars[side].set(" / ".join(type_name for type_name in types if type_name))
			self.battle_hp_vars[side].set(f"HP {fighter.hp} / {maximum_hp}")
			self.battle_hp_bars[side].configure(maximum=maximum_hp or 1, value=fighter.hp)

	def _play_turn(self):
		if not self.battle or self.battle.game_over():
			return
		self.battle_turn_count += 1
		result = self.battle.turn()
		self._update_battle_display()
		if self.battle.game_over():
			if self.battle.draw:
				self.battle_message.set(f"第{self.battle_turn_count}ターン: {result}\n引き分け")
			else:
				winner = "自分" if self.battle.enemy.hp == 0 else "対戦相手"
				self.battle_message.set(f"第{self.battle_turn_count}ターン: {result}\n{winner}の勝利")
			self.next_turn_button.configure(state="disabled")
		else:
			self.battle_message.set(f"第{self.battle_turn_count}ターン: {result}")

	def _return_to_battle_setup(self):
		self.battle = None
		self.next_turn_button.configure(state="disabled")
		self.battle_arena.pack_forget()
		self.battle_setup.pack(fill="both", expand=True)
		self.battle_setup_message.set("")
		self._update_battle_start_state()

	def _update_forms(self, _event=None):
		records = self.pokemon_forms.get(self.pokemon_var.get(), [])
		labels = [form or "通常のすがた" for form, _ in records]
		counts = Counter(labels)
		self.form_api_names = {
			f"{label} [{api_name}]" if counts[label] > 1 else label: api_name
			for label, (_, api_name) in zip(labels, records)
		}
		form_labels = list(self.form_api_names)
		self.form_combo.configure(values=form_labels)
		if form_labels:
			self.form_combo.current(0)
		else:
			self.form_var.set("")

	def _set_value(self, field_name, value):
		self.field_vars[field_name].set(str(value))

	def _calculate(self):
		self.message_var.set("")
		try:
			values = {}
			for field_name, label, minimum, maximum, _ in FIELD_SPECS:
				value = int(self.field_vars[field_name].get())
				if not minimum <= value <= maximum:
					raise ValueError(f"{label}は{minimum}から{maximum}の範囲で入力してください。")
				values[field_name] = value

			api_name = self.form_api_names.get(self.form_var.get())
			if not api_name:
				raise ValueError("ポケモンのフォームを選択してください。")

			base_stats = get_pokemon_status(api_name)
			if not base_stats:
				raise ValueError("ポケモンの種族値を取得できませんでした。")
			base_hp, base_attack = base_stats

			hp = calculate_hp(base_hp, values["level"], values["hp_iv"], values["hp_ev"])
			attack = calculate_status(
				base_attack,
				values["level"],
				values["attack_iv"],
				values["attack_ev"],
				self.nature_var.get(),
			)
		except ValueError as error:
			self.message_var.set(str(error))
			return
		except requests.RequestException as error:
			self.message_var.set(f"PokeAPIからデータを取得できませんでした: {error}")
			return

		self.hp_result.set(str(hp))
		self.attack_result.set(str(attack))


def main():
	root = tk.Tk()
	PokemonCalculator(root)
	root.mainloop()


if __name__ == "__main__":
	main()
