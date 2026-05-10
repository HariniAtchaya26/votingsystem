"""
Vote Results Screen
Election results with vote counts, percentages, and visual bars
Sidebar handles navigation
"""
import tkinter as tk
from gui.theme import (COLORS, FONTS, PAD, make_hover_button)
from database.vote_dao import VoteDAO
from database.voter_dao import VoterDAO


class ResultsScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # ═══ CONTENT HEADER ═════════════════════════════════
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["md"])
        header_inner.pack(fill="x")

        tk.Label(header_inner, text="Election Results",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        btn_refresh = tk.Button(header_inner, text="Refresh",
                                font=FONTS["button"],
                                bg=COLORS["accent"], fg="#FFFFFF",
                                activebackground=COLORS["accent_dim"],
                                relief="flat", cursor="hand2",
                                padx=PAD["md"],
                                command=self._load_results)
        btn_refresh.pack(side="right")
        make_hover_button(btn_refresh, COLORS["accent"],
                          COLORS["accent_dim"])

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ SUMMARY BAR ═══════════════════════════════════
        summary = tk.Frame(self, bg=COLORS["bg_base"], pady=PAD["md"])
        summary.pack(fill="x")

        summary_inner = tk.Frame(summary, bg=COLORS["bg_base"],
                                 padx=PAD["xl"])
        summary_inner.pack(fill="x")

        self.lbl_total_votes = tk.Label(
            summary_inner, text="Total Votes: --",
            font=FONTS["heading"], fg=COLORS["text_primary"],
            bg=COLORS["bg_base"])
        self.lbl_total_votes.pack(side="left")

        self.lbl_total_voters = tk.Label(
            summary_inner, text="Registered: --",
            font=FONTS["body"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_base"])
        self.lbl_total_voters.pack(side="left", padx=(PAD["xl"], 0))

        self.lbl_turnout = tk.Label(
            summary_inner, text="Turnout: --",
            font=FONTS["body_bold"], fg=COLORS["accent"],
            bg=COLORS["bg_base"])
        self.lbl_turnout.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ TABLE HEADER ═══════════════════════════════════
        th_border = tk.Frame(self, bg=COLORS["border"])
        th_border.pack(fill="x", padx=PAD["xl"],
                       pady=(PAD["md"], 0))

        th = tk.Frame(th_border, bg=COLORS["bg_elevated"],
                      padx=PAD["lg"], pady=PAD["sm"])
        th.pack(fill="x", padx=1, pady=(1, 0))

        for text, w in [("RANK", 6), ("CANDIDATE", 20),
                         ("PARTY", 18), ("VOTES", 8),
                         ("%", 8), ("BAR", 22)]:
            tk.Label(th, text=text, font=FONTS["status"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_elevated"],
                     width=w, anchor="w").pack(side="left")

        # ═══ TABLE BODY ════════════════════════════════════
        self.table_frame = tk.Frame(self, bg=COLORS["bg_deep"])
        self.table_frame.pack(fill="both", expand=True,
                              padx=PAD["xl"])

    def _load_results(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        vote_dao = VoteDAO(self.app.db)
        voter_dao = VoterDAO(self.app.db)

        results = vote_dao.get_results()
        total_votes = vote_dao.get_vote_count()
        total_voters = voter_dao.get_voter_count()

        self.lbl_total_votes.config(
            text=f"Total Votes: {total_votes}")
        self.lbl_total_voters.config(
            text=f"Registered: {total_voters}")

        if total_voters > 0:
            turnout = (total_votes / total_voters) * 100
            self.lbl_turnout.config(text=f"Turnout: {turnout:.1f}%")
        else:
            self.lbl_turnout.config(text="Turnout: --")

        if not results:
            tk.Label(self.table_frame, text="No votes cast yet.",
                     font=FONTS["body"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_deep"]).pack(pady=PAD["xl"])
            return

        max_votes = max(r["vote_count"] for r in results)
        if max_votes == 0:
            max_votes = 1

        for rank, row in enumerate(results, 1):
            vote_count = row["vote_count"]
            pct = ((vote_count / total_votes * 100)
                   if total_votes > 0 else 0)
            is_nota = row["is_nota"]

            bg = (COLORS["bg_base"] if rank % 2 == 1
                  else COLORS["bg_elevated"])

            row_border = tk.Frame(self.table_frame,
                                  bg=COLORS["border"])
            row_border.pack(fill="x")

            row_frame = tk.Frame(row_border, bg=bg,
                                 padx=PAD["lg"], pady=PAD["sm"])
            row_frame.pack(fill="x", padx=1, pady=(0, 1))

            rank_color = (COLORS["success"]
                          if rank == 1 and vote_count > 0
                          else COLORS["text_muted"])
            tk.Label(row_frame, text=f"#{rank}",
                     font=FONTS["body_bold"], fg=rank_color,
                     bg=bg, width=6, anchor="w").pack(side="left")

            name_font = (FONTS["body_bold"] if rank == 1
                         else FONTS["body"])
            tk.Label(row_frame, text=row["name"],
                     font=name_font, fg=COLORS["text_primary"],
                     bg=bg, width=20, anchor="w").pack(side="left")

            party_text = "NOTA" if is_nota else row["party"]
            party_color = (COLORS["text_muted"] if is_nota
                           else COLORS["text_secondary"])
            tk.Label(row_frame, text=party_text,
                     font=FONTS["body"], fg=party_color,
                     bg=bg, width=18, anchor="w").pack(side="left")

            tk.Label(row_frame, text=str(vote_count),
                     font=FONTS["mono"], fg=COLORS["text_primary"],
                     bg=bg, width=8, anchor="w").pack(side="left")

            tk.Label(row_frame, text=f"{pct:.1f}%",
                     font=FONTS["mono"], fg=COLORS["accent"],
                     bg=bg, width=8, anchor="w").pack(side="left")

            bar_frame = tk.Frame(row_frame, bg=COLORS["bg_deep"],
                                 width=180, height=16)
            bar_frame.pack(side="left", padx=(4, 0))
            bar_frame.pack_propagate(False)

            bar_width = (int((vote_count / max_votes) * 170)
                         if max_votes > 0 else 0)
            if bar_width > 0:
                bar_color = (COLORS["success"] if rank == 1
                             else COLORS["accent"])
                if is_nota:
                    bar_color = COLORS["text_muted"]
                tk.Frame(bar_frame, bg=bar_color,
                         width=bar_width, height=14).place(x=2, y=1)

    def on_show(self, **kwargs):
        self._load_results()
