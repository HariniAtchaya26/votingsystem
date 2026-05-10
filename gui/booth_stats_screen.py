"""
Booth Statistics Screen
Grid of booth cards showing registered / votes / turnout, plus a
comparison table. (Web-only feature ported into the sidebar UI.)
"""
import tkinter as tk

from gui.theme import COLORS, FONTS, PAD, make_hover_button
from database.booth_dao import BoothDAO


class BoothStatsScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        inner = tk.Frame(header, bg=COLORS["bg_base"],
                         padx=PAD["xl"], pady=PAD["md"])
        inner.pack(fill="x")

        tk.Label(inner, text="Booth Statistics",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        btn_refresh = tk.Button(inner, text="Refresh",
                                font=FONTS["button"],
                                bg=COLORS["accent"], fg="#FFFFFF",
                                activebackground=COLORS["accent_dim"],
                                relief="flat", cursor="hand2",
                                padx=PAD["md"], command=self._reload)
        btn_refresh.pack(side="right")
        make_hover_button(btn_refresh, COLORS["accent"],
                          COLORS["accent_dim"])

        tk.Frame(self, bg=COLORS["accent"], height=2).pack(fill="x")

        self.summary_wrap = tk.Frame(self, bg=COLORS["bg_base"])
        self.summary_wrap.pack(fill="x")
        summary_inner = tk.Frame(self.summary_wrap, bg=COLORS["bg_base"],
                                 padx=PAD["xl"], pady=PAD["sm"])
        summary_inner.pack(fill="x")
        self.lbl_summary = tk.Label(summary_inner, text="",
                                    font=FONTS["body_bold"],
                                    fg=COLORS["text_primary"],
                                    bg=COLORS["bg_base"])
        self.lbl_summary.pack(side="left")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        self.content = tk.Frame(self, bg=COLORS["bg_deep"])
        self.content.pack(fill="both", expand=True,
                          padx=PAD["xl"], pady=PAD["md"])

    def _reload(self):
        for w in self.content.winfo_children():
            w.destroy()

        db = self.app.db
        booths = BoothDAO(db).get_all_active_booths()

        total_registered = 0
        total_votes = 0
        stats = []
        for b in booths:
            v_row = db.fetch_one(
                "SELECT COUNT(*) as c FROM votes WHERE booth_id = ?",
                (b["booth_id"],))
            r_row = db.fetch_one(
                "SELECT COUNT(*) as c FROM voters WHERE booth_id = ?",
                (b["booth_id"],))
            votes = v_row["c"] if v_row else 0
            reg = r_row["c"] if r_row else 0
            pct = round(votes / reg * 100) if reg else 0
            total_registered += reg
            total_votes += votes
            loc = ""
            try:
                loc = b["location"] or ""
            except (KeyError, IndexError):
                loc = ""
            stats.append({"id": b["booth_id"], "name": b["booth_name"],
                          "location": loc, "votes": votes,
                          "registered": reg, "pct": pct})

        self.lbl_summary.config(
            text=f"{len(stats)} active booths   \u2502   "
                 f"{total_registered} registered   \u2502   "
                 f"{total_votes} votes cast")

        if not stats:
            tk.Label(self.content,
                     text="No booths registered yet.\n"
                          "Use 'Register Booth' to add polling stations.",
                     font=FONTS["body"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_deep"]).pack(pady=PAD["xxl"])
            return

        # Grid of cards (3 cols)
        grid = tk.Frame(self.content, bg=COLORS["bg_deep"])
        grid.pack(fill="x", pady=(0, PAD["md"]))
        cols = 3
        for i in range(cols):
            grid.columnconfigure(i, weight=1, uniform="bs")

        current_booth = self.app.current_booth_id
        for i, b in enumerate(stats):
            active = b["votes"] > 0 or b["id"] == current_booth
            self._make_card(grid, b, active).grid(
                row=i // cols, column=i % cols,
                sticky="nsew", padx=PAD["xs"], pady=PAD["xs"])

        # Comparison table
        tk.Label(self.content, text="Booth Comparison",
                 font=FONTS["heading"],
                 fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(anchor="w",
                                            pady=(PAD["md"], PAD["xs"]))

        th_b = tk.Frame(self.content, bg=COLORS["border"])
        th_b.pack(fill="x")
        th = tk.Frame(th_b, bg=COLORS["bg_elevated"],
                      padx=PAD["lg"], pady=PAD["sm"])
        th.pack(fill="x", padx=1, pady=(1, 0))
        for text, w in [("BOOTH", 10), ("NAME", 26),
                         ("LOCATION", 26), ("REG", 6),
                         ("VOTES", 6), ("TURNOUT", 10)]:
            tk.Label(th, text=text, font=FONTS["status"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_elevated"],
                     width=w, anchor="w").pack(side="left")

        body = tk.Frame(self.content, bg=COLORS["bg_deep"])
        body.pack(fill="both", expand=True)

        for i, b in enumerate(stats):
            bg = (COLORS["bg_base"] if i % 2 == 0
                  else COLORS["bg_elevated"])
            rb = tk.Frame(body, bg=COLORS["border"])
            rb.pack(fill="x")
            r = tk.Frame(rb, bg=bg, padx=PAD["lg"], pady=PAD["sm"])
            r.pack(fill="x", padx=1, pady=(0, 1))
            tk.Label(r, text=b["id"], font=FONTS["mono"],
                     fg=COLORS["accent"], bg=bg, width=10,
                     anchor="w").pack(side="left")
            tk.Label(r, text=b["name"], font=FONTS["body_bold"],
                     fg=COLORS["text_primary"], bg=bg, width=26,
                     anchor="w").pack(side="left")
            tk.Label(r, text=b["location"] or "--", font=FONTS["body"],
                     fg=COLORS["text_secondary"], bg=bg, width=26,
                     anchor="w").pack(side="left")
            tk.Label(r, text=str(b["registered"]), font=FONTS["mono"],
                     fg=COLORS["text_primary"], bg=bg, width=6,
                     anchor="w").pack(side="left")
            tk.Label(r, text=str(b["votes"]), font=FONTS["mono"],
                     fg=COLORS["text_primary"], bg=bg, width=6,
                     anchor="w").pack(side="left")
            tk.Label(r, text=f"{b['pct']}%", font=FONTS["mono"],
                     fg=COLORS["accent"], bg=bg, width=10,
                     anchor="w").pack(side="left")

    def _make_card(self, parent, b, is_active):
        outer = tk.Frame(parent, bg=COLORS["border"])
        card = tk.Frame(outer, bg=COLORS["bg_base"],
                        padx=PAD["lg"], pady=PAD["md"])
        card.pack(fill="both", expand=True, padx=1, pady=1)

        accent = COLORS["success"] if is_active else COLORS["warning"]
        tk.Frame(card, bg=accent, height=3).pack(fill="x",
                                                  pady=(0, PAD["sm"]))

        top = tk.Frame(card, bg=COLORS["bg_base"])
        top.pack(fill="x")
        tk.Label(top, text=b["id"], font=FONTS["mono_lg"],
                 fg=COLORS["accent"],
                 bg=COLORS["bg_base"]).pack(side="left")
        tag = "ACTIVE" if is_active else "STANDBY"
        tk.Label(top, text=tag, font=FONTS["status"], fg=accent,
                 bg=COLORS["bg_base"]).pack(side="right")

        tk.Label(card, text=b["name"], font=FONTS["body_bold"],
                 fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"], anchor="w").pack(anchor="w",
                                                         pady=(4, 0))
        tk.Label(card, text=b["location"] or "--", font=FONTS["small"],
                 fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"], anchor="w").pack(anchor="w")

        stats_row = tk.Frame(card, bg=COLORS["bg_base"])
        stats_row.pack(anchor="w", pady=(PAD["sm"], 2))
        tk.Label(stats_row, text=str(b["votes"]),
                 font=FONTS["display_bold"],
                 fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")
        tk.Label(stats_row,
                 text=f"/ {b['registered']} registered",
                 font=FONTS["small"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(side="left",
                                             padx=(PAD["xs"], 0),
                                             pady=(PAD["sm"], 0))

        bar_wrap = tk.Frame(card, bg=COLORS["bg_deep"], height=6)
        bar_wrap.pack(fill="x")
        bar_wrap.pack_propagate(False)
        pct = max(min(b["pct"], 100), 0)
        if pct > 0:
            bar_color = (COLORS["success"] if pct > 60
                         else COLORS["warning"] if pct > 30
                         else COLORS["accent"])
            fill = tk.Frame(bar_wrap, bg=bar_color)
            fill.place(relx=0, rely=0, relwidth=pct / 100.0, relheight=1.0)

        tk.Label(card, text=f"Turnout: {b['pct']}%",
                 font=FONTS["small"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"], anchor="w").pack(anchor="w",
                                                         pady=(4, 0))
        return outer

    def on_show(self, **_kwargs):
        self.app.set_status("Booth Statistics")
        self._reload()
