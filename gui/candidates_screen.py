"""
Candidate Management Screen
Clean data table with inline add form — sidebar handles navigation
"""
import tkinter as tk
from tkinter import messagebox

from gui.theme import (COLORS, FONTS, PAD, create_entry, make_hover_button)


class CandidatesScreen(tk.Frame):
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

        tk.Label(header_inner, text="Manage Candidates",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ ADD FORM ═════════════════════════════════════════
        form_border = tk.Frame(self, bg=COLORS["border"])
        form_border.pack(fill="x", padx=PAD["xl"], pady=PAD["md"])

        form = tk.Frame(form_border, bg=COLORS["bg_base"],
                        padx=PAD["lg"], pady=PAD["md"])
        form.pack(fill="x", padx=1, pady=1)

        tk.Label(form, text="Add New Candidate",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).grid(row=0, column=0,
                                            columnspan=5,
                                            sticky="w",
                                            pady=(0, PAD["sm"]))

        tk.Label(form, text="NAME",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(row=1, column=0,
                                            sticky="w",
                                            padx=(0, PAD["sm"]))
        self.entry_name = create_entry(form, width=25)
        self.entry_name.grid(row=1, column=1, padx=(0, PAD["md"]),
                             ipady=2)

        tk.Label(form, text="PARTY",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(row=1, column=2,
                                            sticky="w",
                                            padx=(0, PAD["sm"]))
        self.entry_party = create_entry(form, width=25)
        self.entry_party.grid(row=1, column=3, padx=(0, PAD["md"]),
                              ipady=2)

        btn_add = tk.Button(form, text="Add",
                            font=FONTS["button"],
                            bg=COLORS["accent"], fg="#FFFFFF",
                            activebackground=COLORS["accent_dim"],
                            relief="flat", cursor="hand2",
                            padx=PAD["md"],
                            command=self._add_candidate)
        btn_add.grid(row=1, column=4)
        make_hover_button(btn_add, COLORS["accent"],
                          COLORS["accent_dim"])

        # ═══ CANDIDATE LIST ══════════════════════════════════
        tk.Label(self, text="Current Candidates",
                 font=FONTS["heading"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(anchor="w",
                                            padx=PAD["xl"],
                                            pady=(PAD["sm"], PAD["xs"]))

        # Table header
        th_border = tk.Frame(self, bg=COLORS["border"])
        th_border.pack(fill="x", padx=PAD["xl"])

        th = tk.Frame(th_border, bg=COLORS["bg_elevated"],
                      padx=PAD["lg"], pady=PAD["sm"])
        th.pack(fill="x", padx=1, pady=(1, 0))

        for text, w in [("ID", 6), ("NAME", 25),
                         ("PARTY", 25), ("TYPE", 10)]:
            tk.Label(th, text=text, font=FONTS["status"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_elevated"],
                     width=w, anchor="w").pack(side="left")

        # Table body
        self.table_frame = tk.Frame(self, bg=COLORS["bg_deep"])
        self.table_frame.pack(fill="both", expand=True, padx=PAD["xl"])

    def _add_candidate(self):
        name = self.entry_name.get().strip()
        party = self.entry_party.get().strip()
        if not name or not party:
            messagebox.showwarning("Input Error",
                                   "Name and Party are required.")
            return
        self.app.db.execute(
            "INSERT INTO candidates (name, party, is_nota) "
            "VALUES (?, ?, 0)",
            (name, party))
        self.entry_name.delete(0, "end")
        self.entry_party.delete(0, "end")
        self._load_candidates()

    def _load_candidates(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        rows = self.app.db.fetch_all(
            "SELECT * FROM candidates ORDER BY candidate_id")

        for i, row in enumerate(rows):
            bg = (COLORS["bg_base"] if i % 2 == 0
                  else COLORS["bg_elevated"])

            row_border = tk.Frame(self.table_frame, bg=COLORS["border"])
            row_border.pack(fill="x")

            row_frame = tk.Frame(row_border, bg=bg,
                                 padx=PAD["lg"], pady=PAD["sm"])
            row_frame.pack(fill="x", padx=1, pady=(0, 1))

            tk.Label(row_frame, text=f"#{row['candidate_id']:02d}",
                     font=FONTS["mono"], fg=COLORS["text_muted"],
                     bg=bg, width=6, anchor="w").pack(side="left")

            tk.Label(row_frame, text=row["name"],
                     font=FONTS["body_bold"],
                     fg=COLORS["text_primary"],
                     bg=bg, width=25, anchor="w").pack(side="left")

            tk.Label(row_frame, text=row["party"],
                     font=FONTS["body"],
                     fg=COLORS["text_secondary"],
                     bg=bg, width=25, anchor="w").pack(side="left")

            type_text = "NOTA" if row["is_nota"] else "Candidate"
            type_color = (COLORS["text_muted"] if row["is_nota"]
                          else COLORS["accent"])
            tk.Label(row_frame, text=type_text,
                     font=FONTS["body_bold"], fg=type_color,
                     bg=bg, width=10, anchor="w").pack(side="left")

    def on_show(self, **kwargs):
        self._load_candidates()
