"""
Officer Login Screen
Dark background with gold-bordered centered card — institutional first impression
"""
import tkinter as tk

from gui.theme import (COLORS, FONTS, PAD, create_entry, make_hover_button)
from database.officer_dao import OfficerDAO
from config.constants import ROLE_REGISTRATION_OFFICER, ROLE_COUNTING_OFFICER


class LoginScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["sidebar_bg"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        bg = COLORS["sidebar_bg"]

        # ═══ CENTERED CONTENT ═══════════════════════════════════
        center = tk.Frame(self, bg=bg)
        center.place(relx=0.5, rely=0.48, anchor="center")

        # Logo icon
        tk.Label(center, text="\u2B21",
                 font=("Segoe UI", 44), fg=COLORS["sidebar_accent"],
                 bg=bg).pack()

        tk.Label(center, text="ELECTION COMMISSION",
                 font=("Bahnschrift SemiBold", 18),
                 fg=COLORS["text_on_dark"], bg=bg).pack(pady=(0, 2))

        tk.Label(center, text="Biometric Voting System",
                 font=("Bahnschrift Light", 12),
                 fg=COLORS["sidebar_text"], bg=bg).pack(pady=(0, 28))

        # ═══ LOGIN CARD ═════════════════════════════════════════
        card_border = tk.Frame(center, bg=COLORS["sidebar_accent"])
        card_border.pack()
        card = tk.Frame(card_border, bg=COLORS["bg_base"],
                        padx=PAD["xxl"], pady=PAD["xl"])
        card.pack(padx=2, pady=2)

        tk.Label(card, text="Officer Login",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(pady=(0, PAD["lg"]))

        # Username
        tk.Label(card, text="USERNAME",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w")
        self.entry_user = create_entry(card, width=30)
        self.entry_user.pack(fill="x", pady=(2, PAD["md"]), ipady=4)

        # Password
        tk.Label(card, text="PASSWORD",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w")
        self.entry_pass = tk.Entry(card, width=30, show="\u2022",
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
        self.entry_pass.pack(fill="x", pady=(2, PAD["lg"]), ipady=4)
        self.entry_pass.bind("<Return>", lambda e: self._login())

        # Sign In button (gold accent)
        self.btn_login = tk.Button(
            card, text="Sign In",
            font=FONTS["button_lg"],
            bg=COLORS["sidebar_accent"], fg=COLORS["sidebar_bg"],
            activebackground="#B8963E",
            activeforeground=COLORS["sidebar_bg"],
            relief="flat", cursor="hand2",
            width=22, pady=10,
            command=self._login)
        self.btn_login.pack()
        make_hover_button(self.btn_login, COLORS["sidebar_accent"], "#B8963E")

        # Status message
        self.lbl_status = tk.Label(card, text="",
                                   font=FONTS["body_bold"],
                                   fg=COLORS["error"],
                                   bg=COLORS["bg_base"])
        self.lbl_status.pack(pady=(PAD["sm"], 0))

        # Default credentials hint
        tk.Label(center, text="admin1 / admin123   \u2502   admin2 / admin456",
                 font=FONTS["small"], fg=COLORS["sidebar_text"],
                 bg=bg).pack(pady=(PAD["lg"], 0))

    def _login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get()

        if not username or not password:
            self.lbl_status.config(text="Enter username and password")
            return

        dao = OfficerDAO(self.app.db)
        officer = dao.authenticate(username, password)

        if officer is None:
            self.lbl_status.config(text="Invalid credentials")
            self.entry_pass.delete(0, "end")
            return

        self.app.current_officer = officer

        if officer["role"] == ROLE_REGISTRATION_OFFICER:
            self.app.set_status(f"Logged in: {officer['full_name']}")
            self.app.show_screen("reg_dashboard")
        elif officer["role"] == ROLE_COUNTING_OFFICER:
            self.app.set_status(f"Logged in: {officer['full_name']}")
            self.app.show_screen("count_dashboard")

    def on_show(self, **kwargs):
        self.entry_user.delete(0, "end")
        self.entry_pass.delete(0, "end")
        self.lbl_status.config(text="")
        self.app.current_officer = None
        self.app.current_booth_id = None
        self.entry_user.focus_set()
