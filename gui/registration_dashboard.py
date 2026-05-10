"""
Registration Officer Dashboard
Stats overview + quick action cards — sidebar handles navigation/logout
"""
import tkinter as tk
from gui.theme import (COLORS, FONTS, PAD, create_status_dot,
                       make_hover_button, ScrollableFrame)


class RegistrationDashboard(tk.Frame):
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

        self.lbl_welcome = tk.Label(
            header_inner, text="Dashboard",
            font=FONTS["display_bold"], fg=COLORS["text_primary"],
            bg=COLORS["bg_base"])
        self.lbl_welcome.pack(side="left")

        self.lbl_officer = tk.Label(
            header_inner, text="",
            font=FONTS["body"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_base"])
        self.lbl_officer.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # Scroll host (everything below the header scrolls together)
        scroll = ScrollableFrame(self, bg=COLORS["bg_deep"])
        scroll.pack(fill="both", expand=True)
        scroll_body = scroll.body

        # ═══ STAT CARDS ═════════════════════════════════════════
        stats_frame = tk.Frame(scroll_body, bg=COLORS["bg_deep"],
                               padx=PAD["xl"], pady=PAD["lg"])
        stats_frame.pack(fill="x")
        stats_frame.columnconfigure((0, 1, 2, 3, 4, 5), weight=1,
                                    uniform="stat")

        self.stat_cards = {}

        stat_defs = [
            ("sensor",  "SENSOR STATUS",     "--", COLORS["accent"]),
            ("voters",  "REGISTERED VOTERS", "0",  COLORS["accent"]),
            ("booths",  "REGISTERED BOOTHS", "0",  COLORS["warning"]),
            ("votes",   "VOTES CAST",        "0",  COLORS["success"]),
            ("turnout", "TURNOUT",           "0%", COLORS["warning"]),
            ("chain",   "CHAIN BLOCKS",      "0",  COLORS["sidebar_accent"]),
        ]

        for col, (key, title, default, color) in enumerate(stat_defs):
            outer = tk.Frame(stats_frame, bg=COLORS["border"])
            outer.grid(row=0, column=col, sticky="nsew",
                       padx=PAD["xs"], pady=PAD["xs"])

            card = tk.Frame(outer, bg=COLORS["bg_base"], padx=PAD["lg"],
                            pady=PAD["md"])
            card.pack(fill="both", expand=True, padx=1, pady=1)

            tk.Label(card, text=title,
                     font=FONTS["status"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_base"]).pack(anchor="w")

            val_row = tk.Frame(card, bg=COLORS["bg_base"])
            val_row.pack(anchor="w", pady=(PAD["xs"], 0))

            dot = create_status_dot(val_row, COLORS["text_muted"], 8)
            dot.pack(side="left", padx=(0, 8))

            lbl = tk.Label(val_row, text=default,
                           font=FONTS["title"], fg=color,
                           bg=COLORS["bg_base"])
            lbl.pack(side="left")

            self.stat_cards[key] = {"label": lbl, "dot": dot}

        # ═══ QUICK ACTIONS ══════════════════════════════════════
        actions_frame = tk.Frame(scroll_body, bg=COLORS["bg_deep"],
                                 padx=PAD["xl"])
        actions_frame.pack(fill="both", expand=True, pady=(0, PAD["lg"]))

        tk.Label(actions_frame, text="Quick Actions",
                 font=FONTS["heading"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(anchor="w", pady=(0, PAD["md"]))

        cards = tk.Frame(actions_frame, bg=COLORS["bg_deep"])
        cards.pack(fill="both", expand=True)
        cards.columnconfigure((0, 1, 2), weight=1, uniform="act")

        self._make_action_card(
            cards, 0, 0, "Register Voter",
            "Enroll new voter with\nface & fingerprint capture",
            COLORS["accent"], self._go_register)

        self._make_action_card(
            cards, 0, 1, "Register Booth",
            "Register voting booths\nbefore starting sessions",
            COLORS["warning"], self._go_booth_register)

        self._make_action_card(
            cards, 0, 2, "Start Vote Casting",
            "Select booth and begin\nvoting session",
            COLORS["success"], self._go_booth_login)

        self._make_action_card(
            cards, 1, 0, "Manage Candidates",
            "Add or view election\ncandidates list",
            COLORS["sidebar_accent"], self._go_candidates)

        self._make_action_card(
            cards, 1, 1, "Booth Statistics",
            "View turnout per booth\nand vote totals",
            COLORS["warning"], self._go_booth_stats)

        self._make_action_card(
            cards, 1, 2, "Blockchain Ledger",
            "Inspect vote blocks &\nchain integrity (SHA-256)",
            COLORS["sidebar_accent"], self._go_blockchain)

    def _make_action_card(self, parent, row, col, title, desc, color, command):
        outer = tk.Frame(parent, bg=COLORS["border"])
        outer.grid(row=row, column=col, sticky="nsew",
                   padx=PAD["xs"], pady=PAD["xs"])

        card = tk.Frame(outer, bg=COLORS["bg_base"],
                        padx=PAD["lg"], pady=PAD["lg"], cursor="hand2")
        card.pack(fill="both", expand=True, padx=1, pady=1)

        # Top color bar
        tk.Frame(card, bg=color, height=3).pack(fill="x", pady=(0, PAD["md"]))

        lbl_title = tk.Label(card, text=title,
                             font=FONTS["heading"],
                             fg=COLORS["text_primary"],
                             bg=COLORS["bg_base"])
        lbl_title.pack(anchor="w")

        lbl_desc = tk.Label(card, text=desc,
                            font=FONTS["body"],
                            fg=COLORS["text_secondary"],
                            bg=COLORS["bg_base"], justify="left")
        lbl_desc.pack(anchor="w", pady=(PAD["xs"], PAD["lg"]))

        btn = tk.Button(card, text="Open",
                        font=FONTS["button"],
                        bg=color, fg="#FFFFFF",
                        activebackground=color,
                        relief="flat", cursor="hand2",
                        padx=PAD["lg"], pady=4,
                        command=command)
        btn.pack(anchor="w")
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        hover = f"#{max(r - 20, 0):02x}{max(g - 20, 0):02x}{max(b - 20, 0):02x}"
        make_hover_button(btn, color, hover)

        # Hover effects on card
        def _on_enter(e, c=card, children=[lbl_title, lbl_desc]):
            c.config(bg=COLORS["bg_elevated"])
            for w in children:
                w.config(bg=COLORS["bg_elevated"])

        def _on_leave(e, c=card, children=[lbl_title, lbl_desc]):
            c.config(bg=COLORS["bg_base"])
            for w in children:
                w.config(bg=COLORS["bg_base"])

        for w in [card, lbl_title, lbl_desc]:
            w.bind("<Enter>", _on_enter)
            w.bind("<Leave>", _on_leave)
            w.bind("<Button-1>", lambda e, cmd=command: cmd())

    def _refresh_status(self):
        from database.voter_dao import VoterDAO
        from database.vote_dao import VoteDAO
        from database.booth_dao import BoothDAO
        from blockchain.chain import BlockchainLedger

        sensor = self.stat_cards["sensor"]
        if self.app.r307 and self.app.r307.is_connected():
            port = self.app.r307.port or "USB"
            sensor["label"].config(text=f"R307 ({port})")
            sensor["dot"].delete("all")
            sensor["dot"].create_oval(1, 1, 7, 7,
                                      fill=COLORS["success"], outline="")
        else:
            sensor["label"].config(text="Simulation")
            sensor["dot"].delete("all")
            sensor["dot"].create_oval(1, 1, 7, 7,
                                      fill=COLORS["warning"], outline="")

        voter_dao = VoterDAO(self.app.db)
        vote_dao = VoteDAO(self.app.db)
        booth_dao = BoothDAO(self.app.db)

        count = voter_dao.get_voter_count()
        self.stat_cards["voters"]["label"].config(text=str(count))
        v_dot = self.stat_cards["voters"]["dot"]
        v_dot.delete("all")
        v_dot.create_oval(1, 1, 7, 7, fill=COLORS["accent"], outline="")

        bcount = booth_dao.get_booth_count()
        self.stat_cards["booths"]["label"].config(text=str(bcount))
        b_dot = self.stat_cards["booths"]["dot"]
        b_dot.delete("all")
        b_dot.create_oval(1, 1, 7, 7, fill=COLORS["warning"], outline="")

        vcount = vote_dao.get_vote_count()
        self.stat_cards["votes"]["label"].config(text=str(vcount))
        vt_dot = self.stat_cards["votes"]["dot"]
        vt_dot.delete("all")
        vt_dot.create_oval(1, 1, 7, 7, fill=COLORS["success"], outline="")

        # Turnout %
        turnout = round(vcount / count * 100) if count else 0
        self.stat_cards["turnout"]["label"].config(text=f"{turnout}%")
        t_dot = self.stat_cards["turnout"]["dot"]
        t_dot.delete("all")
        t_dot.create_oval(1, 1, 7, 7, fill=COLORS["warning"], outline="")

        # Chain blocks
        ledger = BlockchainLedger(self.app.db)
        ledger.ensure_genesis()
        blocks = ledger.get_block_count()
        self.stat_cards["chain"]["label"].config(text=str(blocks))
        c_dot = self.stat_cards["chain"]["dot"]
        c_dot.delete("all")
        c_dot.create_oval(1, 1, 7, 7,
                          fill=COLORS["sidebar_accent"], outline="")

    def _go_register(self):
        self.app.set_status("Registration Mode", COLORS["accent"])
        self.app.show_screen("registration")

    def _go_booth_register(self):
        self.app.set_status("Booth Registration", COLORS["warning"])
        self.app.show_screen("booth_registration")

    def _go_booth_login(self):
        self.app.show_screen("booth_login")

    def _go_candidates(self):
        self.app.set_status("Candidate Management", COLORS["sidebar_accent"])
        self.app.show_screen("candidates")

    def _go_booth_stats(self):
        self.app.set_status("Booth Statistics", COLORS["warning"])
        self.app.show_screen("booth_stats")

    def _go_blockchain(self):
        self.app.set_status("Blockchain Ledger", COLORS["sidebar_accent"])
        self.app.show_screen("blockchain")

    def on_show(self, **kwargs):
        officer = self.app.current_officer
        if officer:
            self.lbl_officer.config(
                text=f"Welcome back, {officer['full_name']}")
        self.app.set_status("Ready")
        self._refresh_status()
