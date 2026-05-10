"""
Voter ID Verification Screen
Clean centered prompt with booth info — part of voting flow
"""
import tkinter as tk
from tkinter import messagebox

from gui.theme import (COLORS, FONTS, PAD, create_entry, make_hover_button)
from database.voter_dao import VoterDAO
from config.constants import STATUS_NOT_VOTED


class VerificationScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # ═══ CONTENT HEADER ═══════════════════════════════════
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["md"])
        header_inner.pack(fill="x")

        tk.Label(header_inner, text="Voter Verification",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        right_info = tk.Frame(header_inner, bg=COLORS["bg_base"])
        right_info.pack(side="right")

        self.lbl_booth = tk.Label(right_info, text="",
                                  font=FONTS["body_bold"],
                                  fg=COLORS["success"],
                                  bg=COLORS["bg_base"])
        self.lbl_booth.pack(side="left", padx=(0, PAD["md"]))

        # End session link
        btn_end = tk.Button(right_info, text="End Session",
                            font=FONTS["body"],
                            bg=COLORS["bg_base"],
                            fg=COLORS["error"],
                            activebackground=COLORS["bg_base"],
                            activeforeground=COLORS["error_dim"],
                            relief="flat", cursor="hand2",
                            command=self._end_session)
        btn_end.pack(side="left")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ CENTER PROMPT ════════════════════════════════════
        center = tk.Frame(self, bg=COLORS["bg_deep"])
        center.place(relx=0.5, rely=0.42, anchor="center")

        tk.Label(center, text="Enter Voter ID",
                 font=FONTS["display"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_deep"]).pack(pady=(0, PAD["xs"]))

        tk.Label(center,
                 text="Identity will be verified before biometric authentication",
                 font=FONTS["body"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(pady=(0, PAD["lg"]))

        # Input card
        input_border = tk.Frame(center, bg=COLORS["border"])
        input_border.pack()
        input_card = tk.Frame(input_border, bg=COLORS["bg_base"],
                              padx=PAD["xl"], pady=PAD["lg"])
        input_card.pack(padx=1, pady=1)

        self.entry_id = tk.Entry(input_card, width=22,
                                 font=("Cascadia Code", 20),
                                 bg=COLORS["input_bg"],
                                 fg=COLORS["text_primary"],
                                 insertbackground=COLORS["accent"],
                                 selectbackground=COLORS["accent"],
                                 selectforeground="#FFFFFF",
                                 relief="flat", justify="center",
                                 highlightthickness=2,
                                 highlightcolor=COLORS["accent"],
                                 highlightbackground=COLORS["input_border"])
        self.entry_id.pack(pady=(0, PAD["md"]))
        self.entry_id.bind("<Return>", lambda e: self._verify())

        self.btn_verify = tk.Button(
            input_card, text="Verify",
            font=FONTS["button_lg"],
            bg=COLORS["accent"], fg="#FFFFFF",
            activebackground=COLORS["accent_dim"],
            activeforeground="#FFFFFF",
            relief="flat", cursor="hand2", width=18, pady=8,
            command=self._verify)
        self.btn_verify.pack()
        make_hover_button(self.btn_verify, COLORS["accent"],
                          COLORS["accent_dim"])

        # Status message
        self.lbl_status = tk.Label(center, text="",
                                   font=FONTS["body_bold"],
                                   fg=COLORS["text_muted"],
                                   bg=COLORS["bg_deep"])
        self.lbl_status.pack(pady=PAD["lg"])

    def _verify(self):
        voter_id = self.entry_id.get().strip()
        if not voter_id:
            messagebox.showwarning("Input Error",
                                   "Please enter your Voter ID.")
            return

        dao = VoterDAO(self.app.db)
        voter = dao.get_voter(voter_id)

        if voter is None:
            self.lbl_status.config(text="Voter not found",
                                   fg=COLORS["error"])
            return

        if voter["is_eligible"] != 1:
            self.lbl_status.config(text="Not eligible to vote",
                                   fg=COLORS["error"])
            return

        if voter["voting_status"] != STATUS_NOT_VOTED:
            self.lbl_status.config(
                text="Already voted \u2014 access denied",
                fg=COLORS["error"])
            return

        self.lbl_status.config(
            text="Verified \u2014 Proceeding to authentication...",
            fg=COLORS["success"])
        self.app.current_voter_id = voter_id
        self.app.set_status("Authenticating", COLORS["warning"])
        self.after(1000, lambda: self.app.show_screen(
            "authentication", voter_id=voter_id))

    def _end_session(self):
        self.app.current_booth_id = None
        self.app.set_status("Session ended")
        self.app.show_screen("reg_dashboard")

    def on_show(self, **kwargs):
        self.entry_id.delete(0, "end")
        self.lbl_status.config(text="")
        if self.app.current_booth_id:
            self.lbl_booth.config(
                text=f"Booth: {self.app.current_booth_id}")
        else:
            self.lbl_booth.config(text="")
        self.entry_id.focus_set()
