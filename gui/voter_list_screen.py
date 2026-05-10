"""
Voter List Screen
Scrollable grid table of all registered voters.
Click any row to open a detail modal with full info and B&W photo.
"""
import tkinter as tk
import json
import io
from tkinter import messagebox
from PIL import Image, ImageTk

from gui.theme import (COLORS, FONTS, PAD, make_hover_button)
from database.voter_dao import VoterDAO


# Column definitions: (header, key, width_weight)
COLUMNS = [
    ("#",         "index",         4),
    ("Voter ID",  "voter_id",     14),
    ("Name",      "name",         14),
    ("Age",       "age",           4),
    ("Phone",     "phone",        10),
    ("Booth",     "booth_id",     10),
    ("Status",    "voting_status", 8),
]


class VoterListScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._photo_refs = []
        self._voters = []
        self._build_ui()

    # ── Build ─────────────────────────────────────────────────

    def _build_ui(self):
        # === HEADER ===
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        h_inner = tk.Frame(header, bg=COLORS["bg_base"],
                           padx=PAD["xl"], pady=PAD["md"])
        h_inner.pack(fill="x")

        tk.Label(h_inner, text="Registered Voters",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        self.lbl_count = tk.Label(h_inner, text="",
                                  font=FONTS["body_bold"],
                                  fg=COLORS["accent"],
                                  bg=COLORS["bg_base"])
        self.lbl_count.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # === TABLE HEADER ROW ===
        th_wrap = tk.Frame(self, bg=COLORS["border"])
        th_wrap.pack(fill="x", padx=PAD["lg"], pady=(PAD["sm"], 0))

        self.th_row = tk.Frame(th_wrap, bg=COLORS["bg_elevated"],
                               padx=PAD["sm"], pady=PAD["sm"])
        self.th_row.pack(fill="x", padx=1, pady=1)

        for col_idx, (label, _key, weight) in enumerate(COLUMNS):
            self.th_row.columnconfigure(col_idx, weight=weight,
                                        uniform="col")
            tk.Label(self.th_row, text=label.upper(),
                     font=FONTS["status"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_elevated"],
                     anchor="w").grid(row=0, column=col_idx,
                                      sticky="ew", padx=4)

        # === SCROLLABLE BODY ===
        body = tk.Frame(self, bg=COLORS["bg_deep"])
        body.pack(fill="both", expand=True, padx=PAD["lg"])

        self.canvas = tk.Canvas(body, bg=COLORS["bg_deep"],
                                highlightthickness=0)
        vsb = tk.Scrollbar(body, orient="vertical",
                           command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vsb.set)

        vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.table = tk.Frame(self.canvas, bg=COLORS["bg_deep"])
        self._win_id = self.canvas.create_window(
            (0, 0), window=self.table, anchor="nw")

        self.table.bind("<Configure>",
                        lambda e: self.canvas.configure(
                            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._resize_table)

        # Mousewheel
        self.canvas.bind("<Enter>",
                         lambda e: self.canvas.bind_all(
                             "<MouseWheel>", self._on_wheel))
        self.canvas.bind("<Leave>",
                         lambda e: self.canvas.unbind_all("<MouseWheel>"))

    def _resize_table(self, event):
        self.canvas.itemconfig(self._win_id, width=event.width)

    def _on_wheel(self, event):
        # Only scroll when content is taller than the visible area
        bbox = self.canvas.bbox("all")
        if bbox is None:
            return
        content_height = bbox[3] - bbox[1]
        visible_height = self.canvas.winfo_height()
        if content_height <= visible_height:
            return
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Load Data ─────────────────────────────────────────────

    def _load_voters(self):
        for w in self.table.winfo_children():
            w.destroy()
        self._photo_refs.clear()

        dao = VoterDAO(self.app.db)
        self._voters = dao.get_all_voters()
        total = len(self._voters)
        self.lbl_count.config(text=f"{total} voter(s)")

        if total == 0:
            tk.Label(self.table, text="No voters registered yet.",
                     font=FONTS["body"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_deep"]).grid(row=0, column=0,
                                                 pady=PAD["xl"])
            return

        # Configure columns same as header
        for col_idx, (_label, _key, weight) in enumerate(COLUMNS):
            self.table.columnconfigure(col_idx, weight=weight,
                                       uniform="col")

        for i, voter in enumerate(self._voters):
            bg = COLORS["bg_base"] if i % 2 == 0 else COLORS["bg_elevated"]
            hover_bg = COLORS["bg_hover"]

            row_frame = tk.Frame(self.table, bg=bg, cursor="hand2")
            row_frame.grid(row=i, column=0, columnspan=len(COLUMNS),
                           sticky="ew", pady=(0, 1))

            for col_idx, (_label, _key, weight) in enumerate(COLUMNS):
                row_frame.columnconfigure(col_idx, weight=weight,
                                          uniform="col")

            cells = []
            for col_idx, (_label, key, _w) in enumerate(COLUMNS):
                if key == "index":
                    text = f"{i + 1}"
                    font = FONTS["mono"]
                    fg = COLORS["text_muted"]
                elif key == "voter_id":
                    text = voter["voter_id"]
                    font = FONTS["mono"]
                    fg = COLORS["accent"]
                elif key == "voting_status":
                    status = voter["voting_status"]
                    text = "Voted" if status == "already_voted" else "Not Voted"
                    font = FONTS["body_bold"]
                    fg = (COLORS["success"] if status == "already_voted"
                          else COLORS["text_muted"])
                elif key == "booth_id":
                    val = voter[key] if key in voter.keys() else ""
                    text = val or "--"
                    font = FONTS["body"]
                    fg = COLORS["text_secondary"]
                elif key == "name":
                    text = voter["name"]
                    font = FONTS["body_bold"]
                    fg = COLORS["text_primary"]
                else:
                    text = str(voter[key])
                    font = FONTS["body"]
                    fg = COLORS["text_secondary"]

                cell = tk.Label(row_frame, text=text, font=font,
                                fg=fg, bg=bg, anchor="w",
                                padx=4, pady=6)
                cell.grid(row=0, column=col_idx, sticky="ew")
                cells.append(cell)

            # Click + hover bindings
            voter_data = dict(voter)  # snapshot
            def on_click(e, v=voter_data):
                self._show_detail(v)
            def on_enter(e, rf=row_frame, cs=cells, hb=hover_bg):
                rf.config(bg=hb)
                for c in cs:
                    c.config(bg=hb)
            def on_leave(e, rf=row_frame, cs=cells, ob=bg):
                rf.config(bg=ob)
                for c in cs:
                    c.config(bg=ob)

            row_frame.bind("<Button-1>", on_click)
            row_frame.bind("<Enter>", on_enter)
            row_frame.bind("<Leave>", on_leave)
            for c in cells:
                c.bind("<Button-1>", on_click)
                c.bind("<Enter>", on_enter)
                c.bind("<Leave>", on_leave)

    # ── Detail Modal ──────────────────────────────────────────

    def _show_detail(self, voter):
        modal = tk.Toplevel(self.app)
        modal.title(f"Voter: {voter['voter_id']}")
        modal.configure(bg=COLORS["bg_deep"])
        modal.resizable(False, False)
        modal.grab_set()

        # Center on parent
        w, h = 480, 520
        px = self.app.winfo_x() + (self.app.winfo_width() - w) // 2
        py = self.app.winfo_y() + (self.app.winfo_height() - h) // 2
        modal.geometry(f"{w}x{h}+{px}+{py}")

        # ── Card ──
        card_border = tk.Frame(modal, bg=COLORS["border"])
        card_border.pack(fill="both", expand=True,
                         padx=PAD["lg"], pady=PAD["lg"])
        card = tk.Frame(card_border, bg=COLORS["bg_base"],
                        padx=PAD["xl"], pady=PAD["lg"])
        card.pack(fill="both", expand=True, padx=1, pady=1)

        # ── Top: Photo + ID ──
        top = tk.Frame(card, bg=COLORS["bg_base"])
        top.pack(fill="x", pady=(0, PAD["md"]))

        # Photo
        photo_border = tk.Frame(top, bg=COLORS["border"])
        photo_border.pack(side="left", padx=(0, PAD["lg"]))

        photo_holder = tk.Frame(photo_border, bg=COLORS["bg_elevated"],
                                width=122, height=122)
        photo_holder.pack(padx=1, pady=1)
        photo_holder.pack_propagate(False)

        photo_data = voter.get("face_photo")
        if photo_data:
            try:
                img = Image.open(io.BytesIO(photo_data))
                img.thumbnail((120, 120), Image.LANCZOS)
                imgtk = ImageTk.PhotoImage(img)
                lbl_img = tk.Label(photo_holder, image=imgtk,
                                   bg=COLORS["bg_elevated"])
                lbl_img.image = imgtk  # prevent GC
                lbl_img.pack(expand=True)
            except Exception:
                tk.Label(photo_holder, text="No Photo",
                         font=FONTS["body"],
                         fg=COLORS["text_muted"],
                         bg=COLORS["bg_elevated"]).pack(expand=True)
        else:
            tk.Label(photo_holder, text="No Photo",
                     font=FONTS["body"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_elevated"]).pack(expand=True)

        # Name + ID badge
        info_top = tk.Frame(top, bg=COLORS["bg_base"])
        info_top.pack(side="left", fill="both", expand=True)

        tk.Label(info_top, text=voter["name"],
                 font=FONTS["display_bold"],
                 fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(anchor="w")

        tk.Label(info_top, text=voter["voter_id"],
                 font=("Cascadia Code", 13),
                 fg=COLORS["accent"],
                 bg=COLORS["bg_base"]).pack(anchor="w", pady=(2, 8))

        # Status badge
        status = voter["voting_status"]
        if status == "already_voted":
            badge_text = "VOTED"
            badge_bg = COLORS["success"]
        else:
            badge_text = "NOT VOTED"
            badge_bg = COLORS["text_muted"]

        badge = tk.Label(info_top, text=f"  {badge_text}  ",
                         font=FONTS["status"],
                         fg="#FFFFFF", bg=badge_bg)
        badge.pack(anchor="w")

        # ── Divider ──
        tk.Frame(card, bg=COLORS["border"], height=1).pack(
            fill="x", pady=PAD["md"])

        # ── Detail Rows ──
        details_frame = tk.Frame(card, bg=COLORS["bg_base"])
        details_frame.pack(fill="both", expand=True)

        booth_id = voter.get("booth_id", "") or "--"
        registered = voter.get("registered_at", "--")
        if registered and registered != "--":
            # Format: 2026-04-05T12:30:45 → 2026-04-05  12:30
            registered = registered.replace("T", "  ")[:18]

        eligible = "Yes" if voter.get("is_eligible", 0) == 1 else "No"

        detail_rows = [
            ("Age",           str(voter["age"])),
            ("Phone",         voter["phone"]),
            ("Address",       voter["address"]),
            ("Booth",         booth_id),
            ("Eligible",      eligible),
            ("Registered",    registered),
        ]

        for i, (label, value) in enumerate(detail_rows):
            row_bg = COLORS["bg_base"] if i % 2 == 0 else COLORS["bg_elevated"]
            row_f = tk.Frame(details_frame, bg=row_bg, padx=PAD["sm"],
                             pady=PAD["xs"])
            row_f.pack(fill="x")
            row_f.columnconfigure(1, weight=1)

            tk.Label(row_f, text=label,
                     font=FONTS["body_bold"],
                     fg=COLORS["text_secondary"],
                     bg=row_bg, width=12, anchor="w").grid(
                row=0, column=0, sticky="w")

            tk.Label(row_f, text=value,
                     font=FONTS["body"],
                     fg=COLORS["text_primary"],
                     bg=row_bg, anchor="w").grid(
                row=0, column=1, sticky="ew")

        # ── Action Buttons ──
        btn_row = tk.Frame(card, bg=COLORS["bg_base"])
        btn_row.pack(fill="x", pady=(PAD["md"], 0))

        btn_delete = tk.Button(
            btn_row, text="Delete Voter",
            font=FONTS["button"],
            bg=COLORS["error"], fg="#FFFFFF",
            activebackground=COLORS["error_dim"],
            relief="flat", cursor="hand2",
            padx=PAD["lg"], pady=4,
            command=lambda: self._delete_voter(voter, modal))
        btn_delete.pack(side="left")
        make_hover_button(btn_delete, COLORS["error"], COLORS["error_dim"])

        btn_close = tk.Button(
            btn_row, text="Close",
            font=FONTS["button"],
            bg=COLORS["accent"], fg="#FFFFFF",
            activebackground=COLORS["accent_dim"],
            relief="flat", cursor="hand2",
            padx=PAD["xl"], pady=4,
            command=modal.destroy)
        btn_close.pack(side="right")
        make_hover_button(btn_close, COLORS["accent"], COLORS["accent_dim"])

        modal.bind("<Escape>", lambda e: modal.destroy())

    # ── Delete Voter ─────────────────────────────────────────

    def _delete_voter(self, voter, modal):
        vid = voter["voter_id"]
        if voter["voting_status"] == "already_voted":
            messagebox.showerror(
                "Cannot Delete",
                f"Voter {vid} has already voted and cannot be removed.",
                parent=modal)
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete voter {vid} ({voter['name']})?\n\n"
            "This will also remove their fingerprint from the sensor.",
            parent=modal)
        if not confirm:
            return

        # 1. Delete fingerprint template from R307 sensor
        fp_position = self._get_fp_position(voter)
        if fp_position is not None and self.app.r307 is not None:
            deleted = self.app.r307.delete_template(fp_position)
            if deleted:
                print(f"[Voter Delete] Removed sensor template at position {fp_position}")
            else:
                print(f"[Voter Delete] Warning: could not remove sensor template {fp_position}")

        # 2. Delete voter from database
        dao = VoterDAO(self.app.db)
        dao.delete_voter(vid)

        messagebox.showinfo("Deleted", f"Voter {vid} has been removed.",
                            parent=modal)
        modal.destroy()
        self._load_voters()

    def _get_fp_position(self, voter):
        """Extract the R307 template position from encrypted fingerprint data."""
        fp_blob = voter.get("fingerprint_data")
        if not fp_blob:
            return None
        try:
            decrypted = self.app.crypto.decrypt(fp_blob)
            data = json.loads(decrypted.decode("utf-8"))
            pos = data.get("template_position")
            return pos
        except Exception as e:
            print(f"[Voter Delete] Could not read fingerprint position: {e}")
            return None

    # ── Screen lifecycle ──────────────────────────────────────

    def on_show(self, **kwargs):
        self._load_voters()
