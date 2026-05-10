"""
Booth Login Screen — Vote Casting Session Entry
Officer selects a registered booth and re-authenticates to start a voting session
Sidebar handles back navigation
"""
import tkinter as tk
from tkinter import ttk

from gui.theme import (COLORS, FONTS, PAD, create_entry, make_hover_button)
from database.officer_dao import OfficerDAO
from database.booth_dao import BoothDAO


class BoothLoginScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # ═══ CONTENT HEADER ═════════════════════════════════════
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["lg"])
        header_inner.pack(fill="x")

        tk.Label(header_inner, text="Start Vote Casting Session",
                 font=FONTS["display_bold"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ CENTER FORM ════════════════════════════════════════
        center = tk.Frame(self, bg=COLORS["bg_deep"])
        center.place(relx=0.5, rely=0.44, anchor="center")

        tk.Label(center, text="Booth Authentication",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_deep"]).pack(pady=(0, PAD["xs"]))

        tk.Label(center,
                 text="Enter booth details and officer credentials to begin",
                 font=FONTS["body"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(pady=(0, PAD["lg"]))

        # Form card
        card_border = tk.Frame(center, bg=COLORS["border"])
        card_border.pack()
        card = tk.Frame(card_border, bg=COLORS["bg_base"],
                        padx=PAD["xxl"], pady=PAD["xl"])
        card.pack(padx=1, pady=1)

        # Booth Selection
        tk.Label(card, text="SELECT BOOTH",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w")

        style = ttk.Style()
        style.configure("Booth.TCombobox", font=FONTS["body"])

        self.booth_var = tk.StringVar()
        self.combo_booth = ttk.Combobox(
            card, textvariable=self.booth_var,
            state="readonly", width=28,
            font=FONTS["body"])
        self.combo_booth.pack(fill="x", pady=(2, PAD["md"]), ipady=4)

        self._booth_map = {}  # display string -> booth_id

        # Separator
        tk.Frame(card, bg=COLORS["border"], height=1).pack(fill="x",
                                                            pady=PAD["sm"])

        tk.Label(card, text="Officer Re-Authentication",
                 font=FONTS["heading_sm"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(anchor="w",
                                            pady=(PAD["sm"], PAD["sm"]))

        # Officer Username
        tk.Label(card, text="OFFICER USERNAME",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w")
        self.entry_officer = create_entry(card, width=30)
        self.entry_officer.pack(fill="x", pady=(2, PAD["md"]), ipady=4)

        # Officer Password
        tk.Label(card, text="OFFICER PASSWORD",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w")
        self.entry_password = tk.Entry(card, width=30, show="\u2022",
                                       font=FONTS["body"],
                                       bg=COLORS["input_bg"],
                                       fg=COLORS["text_primary"],
                                       insertbackground=COLORS["accent"],
                                       selectbackground=COLORS["accent"],
                                       selectforeground="#FFFFFF",
                                       relief="flat",
                                       highlightthickness=1,
                                       highlightcolor=COLORS["input_focus"],
                                       highlightbackground=COLORS["input_border"])
        self.entry_password.pack(fill="x", pady=(2, PAD["lg"]), ipady=4)
        self.entry_password.bind("<Return>", lambda e: self._start_session())

        # Start Session button
        self.btn_start = tk.Button(
            card, text="Start Voting Session",
            font=FONTS["button_lg"],
            bg=COLORS["success"], fg="#FFFFFF",
            activebackground=COLORS["success_dim"],
            relief="flat", cursor="hand2",
            width=24, pady=10,
            command=self._start_session)
        self.btn_start.pack()
        make_hover_button(self.btn_start, COLORS["success"],
                          COLORS["success_dim"])

        # Status message
        self.lbl_status = tk.Label(card, text="",
                                   font=FONTS["body_bold"],
                                   fg=COLORS["error"],
                                   bg=COLORS["bg_base"])
        self.lbl_status.pack(pady=(PAD["sm"], 0))

    def _start_session(self):
        selected = self.booth_var.get()
        booth_id = self._booth_map.get(selected, "")
        username = self.entry_officer.get().strip()
        password = self.entry_password.get()

        if not booth_id:
            self.lbl_status.config(text="Select a registered booth")
            return

        if not username or not password:
            self.lbl_status.config(text="Enter officer credentials")
            return

        dao = OfficerDAO(self.app.db)
        officer = dao.authenticate(username, password)

        if officer is None:
            self.lbl_status.config(text="Invalid officer credentials")
            self.entry_password.delete(0, "end")
            return

        self.app.current_booth_id = booth_id
        self.lbl_status.config(text="")

        self.app.set_status(
            f"Voting Session  \u00B7  Booth: {booth_id}", COLORS["success"])
        self.app.show_screen("verification")

    def _load_booths(self):
        dao = BoothDAO(self.app.db)
        booths = dao.get_all_active_booths()
        self._booth_map.clear()
        display_list = []
        for b in booths:
            label = f"{b['booth_id']} — {b['booth_name']}"
            if b["location"]:
                label += f" ({b['location']})"
            display_list.append(label)
            self._booth_map[label] = b["booth_id"]
        self.combo_booth["values"] = display_list
        self.booth_var.set("")

    def on_show(self, **kwargs):
        self.booth_var.set("")
        self.entry_officer.delete(0, "end")
        self.entry_password.delete(0, "end")
        self.lbl_status.config(text="")

        self._load_booths()

        if not self._booth_map:
            self.lbl_status.config(
                text="No booths registered. Register booths first.",
                fg=COLORS["warning"])

        if self.app.current_officer:
            self.entry_officer.insert(
                0, self.app.current_officer["username"])

        self.combo_booth.focus_set()
