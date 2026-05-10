"""
Booth Registration Screen
Register voting booths with ID, name, and location — sidebar handles navigation
"""
import tkinter as tk
from tkinter import messagebox

from gui.theme import (COLORS, FONTS, PAD, create_entry, make_hover_button)
from database.booth_dao import BoothDAO


class BoothRegistrationScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # === CONTENT HEADER ===
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["md"])
        header_inner.pack(fill="x")

        tk.Label(header_inner, text="Booth Registration",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        self.lbl_count = tk.Label(header_inner, text="",
                                  font=FONTS["body_bold"],
                                  fg=COLORS["accent"],
                                  bg=COLORS["bg_base"])
        self.lbl_count.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # === ADD FORM ===
        form_border = tk.Frame(self, bg=COLORS["border"])
        form_border.pack(fill="x", padx=PAD["xl"], pady=PAD["md"])

        form = tk.Frame(form_border, bg=COLORS["bg_base"],
                        padx=PAD["lg"], pady=PAD["md"])
        form.pack(fill="x", padx=1, pady=1)

        tk.Label(form, text="Register New Booth",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).grid(row=0, column=0,
                                            columnspan=7,
                                            sticky="w",
                                            pady=(0, PAD["sm"]))

        tk.Label(form, text="BOOTH ID",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(row=1, column=0,
                                            sticky="w",
                                            padx=(0, PAD["sm"]))
        self.entry_id = create_entry(form, width=15)
        self.entry_id.grid(row=1, column=1, padx=(0, PAD["md"]),
                           ipady=2)

        tk.Label(form, text="NAME",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(row=1, column=2,
                                            sticky="w",
                                            padx=(0, PAD["sm"]))
        self.entry_name = create_entry(form, width=20)
        self.entry_name.grid(row=1, column=3, padx=(0, PAD["md"]),
                             ipady=2)

        tk.Label(form, text="LOCATION",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(row=1, column=4,
                                            sticky="w",
                                            padx=(0, PAD["sm"]))
        self.entry_location = create_entry(form, width=20)
        self.entry_location.grid(row=1, column=5, padx=(0, PAD["md"]),
                                 ipady=2)

        btn_add = tk.Button(form, text="Register",
                            font=FONTS["button"],
                            bg=COLORS["success"], fg="#FFFFFF",
                            activebackground=COLORS["success_dim"],
                            relief="flat", cursor="hand2",
                            padx=PAD["md"],
                            command=self._add_booth)
        btn_add.grid(row=1, column=6)
        make_hover_button(btn_add, COLORS["success"],
                          COLORS["success_dim"])

        # === BOOTH LIST ===
        tk.Label(self, text="Registered Booths",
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

        for text, w in [("BOOTH ID", 15), ("NAME", 20),
                         ("LOCATION", 20), ("STATUS", 10)]:
            tk.Label(th, text=text, font=FONTS["status"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_elevated"],
                     width=w, anchor="w").pack(side="left")

        # Table body
        self.table_frame = tk.Frame(self, bg=COLORS["bg_deep"])
        self.table_frame.pack(fill="both", expand=True, padx=PAD["xl"])

    def _add_booth(self):
        booth_id = self.entry_id.get().strip()
        name = self.entry_name.get().strip()
        location = self.entry_location.get().strip()

        if not booth_id or not name:
            messagebox.showwarning("Input Error",
                                   "Booth ID and Name are required.")
            return

        dao = BoothDAO(self.app.db)
        if dao.booth_exists(booth_id):
            messagebox.showerror("Duplicate",
                                 f"Booth '{booth_id}' already exists.")
            return

        dao.create_booth(booth_id, name, location)
        self.entry_id.delete(0, "end")
        self.entry_name.delete(0, "end")
        self.entry_location.delete(0, "end")
        self._load_booths()

    def _load_booths(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        dao = BoothDAO(self.app.db)
        rows = dao.get_all_booths()

        self.lbl_count.config(text=f"{len(rows)} booth(s) registered")

        if not rows:
            tk.Label(self.table_frame,
                     text="No booths registered yet.",
                     font=FONTS["body"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_deep"]).pack(pady=PAD["xl"])
            return

        for i, row in enumerate(rows):
            bg = (COLORS["bg_base"] if i % 2 == 0
                  else COLORS["bg_elevated"])

            row_border = tk.Frame(self.table_frame, bg=COLORS["border"])
            row_border.pack(fill="x")

            row_frame = tk.Frame(row_border, bg=bg,
                                 padx=PAD["lg"], pady=PAD["sm"])
            row_frame.pack(fill="x", padx=1, pady=(0, 1))

            tk.Label(row_frame, text=row["booth_id"],
                     font=FONTS["mono"], fg=COLORS["text_primary"],
                     bg=bg, width=15, anchor="w").pack(side="left")

            tk.Label(row_frame, text=row["booth_name"],
                     font=FONTS["body_bold"],
                     fg=COLORS["text_primary"],
                     bg=bg, width=20, anchor="w").pack(side="left")

            tk.Label(row_frame, text=row["location"] or "--",
                     font=FONTS["body"],
                     fg=COLORS["text_secondary"],
                     bg=bg, width=20, anchor="w").pack(side="left")

            status = "Active" if row["is_active"] else "Inactive"
            color = COLORS["success"] if row["is_active"] else COLORS["text_muted"]
            tk.Label(row_frame, text=status,
                     font=FONTS["body_bold"], fg=color,
                     bg=bg, width=10, anchor="w").pack(side="left")

    def on_show(self, **kwargs):
        self.entry_id.delete(0, "end")
        self.entry_name.delete(0, "end")
        self.entry_location.delete(0, "end")
        self._load_booths()
