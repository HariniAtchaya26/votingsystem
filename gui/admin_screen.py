"""
Admin Dashboard - Operator home screen
Professional clean design with action cards
"""
import tkinter as tk
from gui.theme import (COLORS, FONTS, PAD, create_status_dot, make_hover_button)


class AdminScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # ═══ PAGE HEADER ═════════════════════════════════════
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")

        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["lg"])
        header_inner.pack(fill="x")

        # Title
        tk.Label(header_inner, text="Operator Dashboard",
                 font=FONTS["display"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        # System status badge
        badge = tk.Frame(header_inner, bg=COLORS["bg_base"])
        badge.pack(side="right")
        self.dot_secure = create_status_dot(badge, COLORS["success"], 8)
        self.dot_secure.pack(side="left", padx=(0, 6))
        tk.Label(badge, text="System Active",
                 font=FONTS["body_bold"], fg=COLORS["success"],
                 bg=COLORS["bg_base"]).pack(side="left")

        # Bottom border
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ STATUS ROW ═════════════════════════════════════
        status_bar = tk.Frame(self, bg=COLORS["bg_base"], pady=PAD["sm"])
        status_bar.pack(fill="x")

        status_inner = tk.Frame(status_bar, bg=COLORS["bg_base"],
                                padx=PAD["xl"])
        status_inner.pack(fill="x")

        self.status_items = {}
        items = [
            ("sensor", "SENSOR"),
            ("voters", "REGISTERED"),
            ("votes", "VOTES CAST"),
            ("booth", "BOOTH"),
        ]
        for key, label in items:
            frame = tk.Frame(status_inner, bg=COLORS["bg_base"])
            frame.pack(side="left", padx=(0, PAD["xxl"]))

            tk.Label(frame, text=label,
                     font=FONTS["status"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_base"]).pack(anchor="w")

            val_row = tk.Frame(frame, bg=COLORS["bg_base"])
            val_row.pack(anchor="w")

            dot = create_status_dot(val_row, COLORS["text_muted"], 7)
            dot.pack(side="left", padx=(0, 6))

            lbl = tk.Label(val_row, text="--",
                           font=FONTS["body_bold"], fg=COLORS["text_primary"],
                           bg=COLORS["bg_base"])
            lbl.pack(side="left")

            self.status_items[key] = {"label": lbl, "dot": dot}

        # Refresh button
        btn_refresh = tk.Button(status_inner, text="Refresh",
                                font=FONTS["small"],
                                bg=COLORS["bg_elevated"],
                                fg=COLORS["text_secondary"],
                                activebackground=COLORS["bg_hover"],
                                relief="flat", cursor="hand2",
                                padx=12, pady=4,
                                command=self._refresh_status)
        btn_refresh.pack(side="right")
        make_hover_button(btn_refresh, COLORS["bg_elevated"], COLORS["bg_hover"])

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ MAIN ACTION AREA ════════════════════════════════
        main = tk.Frame(self, bg=COLORS["bg_deep"])
        main.pack(fill="both", expand=True, padx=PAD["xl"], pady=PAD["lg"])

        # Section label
        tk.Label(main, text="Quick Actions",
                 font=FONTS["heading"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(anchor="w", pady=(0, PAD["md"]))

        # Action cards row
        cards_frame = tk.Frame(main, bg=COLORS["bg_deep"])
        cards_frame.pack(fill="both", expand=True)
        cards_frame.columnconfigure((0, 1, 2), weight=1, uniform="col")

        # Card 1: Register
        self._make_action_card(
            cards_frame, 0,
            title="Register Voter",
            desc="Enroll new voter with\nface & fingerprint capture",
            color=COLORS["accent"],
            command=self._go_register
        )

        # Card 2: Start Voting
        self._make_action_card(
            cards_frame, 1,
            title="Cast Vote",
            desc="Verify voter identity\nand cast ballot",
            color=COLORS["success"],
            command=self._go_verify
        )

        # Card 3: Manage Candidates
        self._make_action_card(
            cards_frame, 2,
            title="Manage Candidates",
            desc="Add or view election\ncandidates list",
            color=COLORS["warning"],
            command=self._go_candidates
        )

    def _make_action_card(self, parent, col, title, desc, color, command):
        """Build a clickable action card."""
        outer = tk.Frame(parent, bg=COLORS["border"])
        outer.grid(row=0, column=col, sticky="nsew",
                   padx=PAD["sm"], pady=PAD["sm"])

        card = tk.Frame(outer, bg=COLORS["bg_base"],
                        padx=PAD["lg"], pady=PAD["lg"], cursor="hand2")
        card.pack(fill="both", expand=True, padx=1, pady=1)

        # Left accent bar
        tk.Frame(card, bg=color, height=4).pack(fill="x", pady=(0, PAD["lg"]))

        # Title
        lbl_title = tk.Label(card, text=title,
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"])
        lbl_title.pack(anchor="w")

        # Description
        lbl_desc = tk.Label(card, text=desc,
                 font=FONTS["body"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_base"], justify="left")
        lbl_desc.pack(anchor="w", pady=(PAD["xs"], PAD["lg"]))

        # Action button
        btn = tk.Button(card, text="Open",
                        font=FONTS["button"],
                        bg=color, fg="#FFFFFF",
                        activebackground=color,
                        relief="flat", cursor="hand2",
                        padx=PAD["lg"], pady=4,
                        command=command)
        btn.pack(anchor="w")
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        hover = f"#{max(r-20,0):02x}{max(g-20,0):02x}{max(b-20,0):02x}"
        make_hover_button(btn, color, hover)

        # Card hover
        def _on_enter(e, c=card, children=[lbl_title, lbl_desc]):
            c.config(bg=COLORS["bg_elevated"])
            for w in children:
                w.config(bg=COLORS["bg_elevated"])

        def _on_leave(e, c=card, children=[lbl_title, lbl_desc]):
            c.config(bg=COLORS["bg_base"])
            for w in children:
                w.config(bg=COLORS["bg_base"])

        card.bind("<Enter>", _on_enter)
        card.bind("<Leave>", _on_leave)
        for widget in [lbl_title, lbl_desc]:
            widget.bind("<Enter>", _on_enter)
            widget.bind("<Leave>", _on_leave)
            widget.bind("<Button-1>", lambda e, cmd=command: cmd())
        card.bind("<Button-1>", lambda e, cmd=command: cmd())

    def _refresh_status(self):
        from database.voter_dao import VoterDAO
        from database.vote_dao import VoteDAO

        # Sensor status
        sensor = self.status_items["sensor"]
        if self.app.r307 and self.app.r307.is_connected():
            port = self.app.r307.port or "USB"
            sensor["label"].config(text=f"R307 on {port}")
            sensor["dot"].delete("all")
            sensor["dot"].create_oval(1, 1, 6, 6, fill=COLORS["success"], outline="")
        else:
            sensor["label"].config(text="Simulation mode")
            sensor["dot"].delete("all")
            sensor["dot"].create_oval(1, 1, 6, 6, fill=COLORS["warning"], outline="")

        # Counts
        voter_dao = VoterDAO(self.app.db)
        vote_dao = VoteDAO(self.app.db)

        self.status_items["voters"]["label"].config(
            text=str(voter_dao.get_voter_count()))
        v_dot = self.status_items["voters"]["dot"]
        v_dot.delete("all")
        v_dot.create_oval(1, 1, 6, 6, fill=COLORS["accent"], outline="")

        self.status_items["votes"]["label"].config(
            text=str(vote_dao.get_vote_count()))
        vt_dot = self.status_items["votes"]["dot"]
        vt_dot.delete("all")
        vt_dot.create_oval(1, 1, 6, 6, fill=COLORS["accent"], outline="")

        booth_id = getattr(self.app, 'current_booth_id', None) or "Not set"
        self.status_items["booth"]["label"].config(text=booth_id)
        b_dot = self.status_items["booth"]["dot"]
        b_dot.delete("all")
        b_dot.create_oval(1, 1, 6, 6, fill=COLORS["success"], outline="")

    def _go_register(self):
        self.app.set_status("Registration Mode", COLORS["accent"])
        self.app.show_screen("registration")

    def _go_verify(self):
        self.app.set_status("Voting Mode", COLORS["success"])
        self.app.show_screen("verification")

    def _go_candidates(self):
        self.app.set_status("Candidate Management", COLORS["warning"])
        self.app.show_screen("candidates")

    def on_show(self, **kwargs):
        self.app.set_status("Ready")
        self._refresh_status()
