"""
Ballot & Vote Casting Screen
Candidate cards grid, confirmation step, and vote receipt
"""
import tkinter as tk
from tkinter import messagebox
import uuid
from datetime import datetime

from gui.theme import (COLORS, FONTS, PAD, make_hover_button,
                       ScrollableFrame)
from database.voter_dao import VoterDAO
from database.vote_dao import VoteDAO
from security.hashing import hash_vote
from blockchain.chain import BlockchainLedger
from config.constants import STATUS_ALREADY_VOTED


# Symbol pool for candidate badges (matches the web ballot palette)
CANDIDATE_SYMBOLS = ["\U0001F331", "\u2B50", "\U0001F525",
                     "\U0001F54A", "\u26A1", "\U0001F30A",
                     "\U0001F33B", "\U0001F981", "\U0001F418",
                     "\U0001F343"]
CANDIDATE_COLORS  = ["#10B981", "#3B82F6", "#EF4444",
                     "#8B5CF6", "#F59E0B", "#14B8A6",
                     "#EC4899", "#0EA5E9", "#84CC16", "#F97316"]


class VotingScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._voter_id = None
        self._selected_candidate = None
        self._candidate_widgets = []
        self._build_ui()

    def _build_ui(self):
        # ═══ CONTENT HEADER ═══════════════════════════════════
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["md"])
        header_inner.pack(fill="x")

        tk.Label(header_inner, text="Official Ballot",
                 font=FONTS["display_bold"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        self.lbl_voter_badge = tk.Label(
            header_inner, text="",
            font=FONTS["body_bold"], fg=COLORS["success"],
            bg=COLORS["bg_base"])
        self.lbl_voter_badge.pack(side="right")

        tk.Frame(self, bg=COLORS["accent"], height=2).pack(fill="x")

        # Instruction
        instr = tk.Frame(self, bg=COLORS["bg_base"], pady=PAD["sm"])
        instr.pack(fill="x")
        tk.Label(instr,
                 text=("Select one candidate below. Press Confirm to "
                       "cast your vote. This action is final."),
                 font=FONTS["small"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_base"]).pack()

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ CONFIRM BAR (bottom) — pack FIRST
        self.confirm_bar = tk.Frame(self, bg=COLORS["bg_base"])
        self.confirm_bar.pack(fill="x", side="bottom")

        # ═══ CANDIDATES AREA (scrollable)
        self._scroll_host = ScrollableFrame(self, bg=COLORS["bg_deep"])
        self._scroll_host.pack(fill="both", expand=True,
                               padx=PAD["xl"], pady=PAD["md"])
        self.scroll_frame = self._scroll_host.body
        self.scroll_frame.configure(bg=COLORS["bg_deep"])

        tk.Frame(self.confirm_bar, bg=COLORS["border"],
                 height=1).pack(fill="x")

        bar_inner = tk.Frame(self.confirm_bar, bg=COLORS["bg_base"],
                             padx=PAD["xl"], pady=PAD["md"])
        bar_inner.pack(fill="x")

        self.lbl_selection = tk.Label(
            bar_inner, text="No candidate selected",
            font=FONTS["heading"], fg=COLORS["text_muted"],
            bg=COLORS["bg_base"])
        self.lbl_selection.pack(side="left")

        self.btn_confirm = tk.Button(
            bar_inner, text="Confirm & Cast Vote",
            font=FONTS["button_lg"],
            bg=COLORS["bg_elevated"], fg=COLORS["text_muted"],
            relief="flat", state="disabled", width=22, pady=8,
            command=self._confirm_vote)
        self.btn_confirm.pack(side="right")

    # ── Load Candidates ───────────────────────────────────────

    def _load_candidates(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self._candidate_widgets.clear()
        self._selected_candidate = None

        rows = self.app.db.fetch_all(
            "SELECT * FROM candidates ORDER BY is_nota ASC, candidate_id ASC")
        if not rows:
            tk.Label(self.scroll_frame, text="No candidates available.",
                     font=FONTS["body"], fg=COLORS["error"],
                     bg=COLORS["bg_deep"]).pack(pady=PAD["xl"])
            return

        self.scroll_frame.columnconfigure((0, 1), weight=1, uniform="col")

        non_nota_idx = 0
        for idx, row in enumerate(rows):
            cid = row["candidate_id"]
            name = row["name"]
            party = row["party"]
            is_nota = row["is_nota"]

            r, c = divmod(idx, 2)

            outer = tk.Frame(self.scroll_frame, bg=COLORS["border"])
            outer.grid(row=r, column=c, sticky="nsew",
                       padx=PAD["xs"], pady=PAD["xs"])

            card = tk.Frame(outer, bg=COLORS["bg_base"],
                            padx=PAD["lg"], pady=PAD["md"],
                            cursor="hand2")
            card.pack(fill="both", expand=True, padx=1, pady=1)

            if is_nota:
                accent = COLORS["text_muted"]
                tag = "NOTA"
                symbol = "\u274C"
            else:
                accent = CANDIDATE_COLORS[non_nota_idx % len(CANDIDATE_COLORS)]
                symbol = CANDIDATE_SYMBOLS[non_nota_idx % len(CANDIDATE_SYMBOLS)]
                tag = party
                non_nota_idx += 1

            tk.Frame(card, bg=accent, height=3).pack(
                fill="x", pady=(0, PAD["sm"]))

            head_row = tk.Frame(card, bg=COLORS["bg_base"])
            head_row.pack(fill="x")

            symbol_badge = tk.Canvas(head_row, width=56, height=56,
                                     bg=COLORS["bg_base"],
                                     highlightthickness=0)
            symbol_badge.create_oval(2, 2, 54, 54,
                                     fill=accent, outline="")
            symbol_badge.create_text(28, 30, text=symbol,
                                     font=("Segoe UI Emoji", 22),
                                     fill="#FFFFFF")
            symbol_badge.pack(side="left", padx=(0, PAD["md"]))

            text_col = tk.Frame(head_row, bg=COLORS["bg_base"])
            text_col.pack(side="left", fill="x", expand=True)

            tk.Label(text_col, text=f"#{cid:02d}",
                     font=FONTS["small"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_base"]).pack(anchor="w")

            tk.Label(text_col, text=name,
                     font=FONTS["title"], fg=COLORS["text_primary"],
                     bg=COLORS["bg_base"]).pack(anchor="w")

            tk.Label(text_col, text=tag,
                     font=FONTS["body"], fg=COLORS["text_secondary"],
                     bg=COLORS["bg_base"]).pack(anchor="w",
                                                pady=(2, PAD["sm"]))

            radio_lbl = tk.Label(card, text="Select",
                                 font=FONTS["body_bold"],
                                 fg=COLORS["text_muted"],
                                 bg=COLORS["bg_base"])
            radio_lbl.pack(anchor="e")

            self._candidate_widgets.append({
                "id": cid, "name": name, "party": party,
                "outer": outer, "card": card,
                "radio": radio_lbl, "accent": accent,
                "symbol_badge": symbol_badge,
            })

            click_target = [card, head_row, text_col, radio_lbl,
                            symbol_badge] + list(text_col.winfo_children())
            for w in click_target:
                w.bind("<Button-1>",
                       lambda e, c_id=cid: self._select(c_id))

    def _select(self, candidate_id):
        self._selected_candidate = candidate_id

        def recolor(widget, bg):
            try:
                widget.config(bg=bg)
            except tk.TclError:
                pass
            for child in widget.winfo_children():
                if isinstance(child, (tk.Frame, tk.Label, tk.Canvas)):
                    recolor(child, bg)

        for item in self._candidate_widgets:
            if item["id"] == candidate_id:
                item["outer"].config(bg=item["accent"])
                recolor(item["card"], COLORS["bg_elevated"])
                item["radio"].config(text="Selected",
                                     fg=item["accent"])
                self.lbl_selection.config(
                    text=f"Selected: {item['name']} ({item['party']})",
                    fg=COLORS["text_primary"])
            else:
                item["outer"].config(bg=COLORS["border"])
                recolor(item["card"], COLORS["bg_base"])
                item["radio"].config(text="Select",
                                     fg=COLORS["text_muted"])

        self.btn_confirm.config(state="normal",
                                bg=COLORS["success"],
                                fg="#FFFFFF",
                                cursor="hand2")
        make_hover_button(self.btn_confirm, COLORS["success"],
                          COLORS["success_dim"])

    # ── Vote Casting ──────────────────────────────────────────

    def _confirm_vote(self):
        if self._selected_candidate is None:
            return

        sel = self.lbl_selection.cget("text")
        if not messagebox.askyesno(
                "Confirm Your Vote",
                f"{sel}\n\n"
                "This action is FINAL and cannot be reversed.\n\n"
                "Do you confirm?"):
            return

        self._cast_vote()

    def _cast_vote(self):
        vote_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        booth_id = self.app.current_booth_id or "UNKNOWN"
        vote_hash_val = hash_vote(
            self._voter_id, self._selected_candidate,
            booth_id, timestamp)

        # Anchor the vote to the blockchain ledger (web parity)
        ledger = BlockchainLedger(self.app.db)
        ledger.ensure_genesis()
        block = ledger.add_vote_block(vote_hash_val, booth_id)

        VoteDAO(self.app.db).create_vote(
            vote_id, self._voter_id, self._selected_candidate,
            vote_hash_val, booth_id, timestamp,
            block_index=block["index"])

        VoterDAO(self.app.db).update_voting_status(
            self._voter_id, STATUS_ALREADY_VOTED)

        self._show_receipt(vote_id, vote_hash_val, timestamp, block)

    # ── Vote Receipt ──────────────────────────────────────────

    def _show_receipt(self, vote_id, vote_hash, timestamp, block=None):
        for widget in self.winfo_children():
            widget.destroy()

        self.configure(bg=COLORS["bg_deep"])

        receipt = tk.Frame(self, bg=COLORS["bg_deep"])
        receipt.place(relx=0.5, rely=0.45, anchor="center")

        # Success icon
        tk.Label(receipt, text="\u2714",
                 font=("Segoe UI", 56), fg=COLORS["success"],
                 bg=COLORS["bg_deep"]).pack()

        tk.Label(receipt, text="Vote Recorded",
                 font=FONTS["display_bold"], fg=COLORS["success"],
                 bg=COLORS["bg_deep"]).pack(pady=(0, PAD["xs"]))

        tk.Label(receipt, text="Your vote has been securely stored",
                 font=FONTS["body"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_deep"]).pack(pady=(0, PAD["xl"]))

        # Receipt card
        card_b = tk.Frame(receipt, bg=COLORS["border"])
        card_b.pack()
        card = tk.Frame(card_b, bg=COLORS["bg_base"],
                        padx=PAD["xl"], pady=PAD["lg"])
        card.pack(padx=1, pady=1)

        tk.Label(card, text="Vote Receipt",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(anchor="w",
                                            pady=(0, PAD["sm"]))

        booth_id = self.app.current_booth_id or "UNKNOWN"
        details = [
            ("Vote ID", vote_id[:20] + "..."),
            ("Hash", vote_hash[:28] + "..."),
            ("Time", timestamp),
            ("Booth", booth_id),
        ]
        if block is not None:
            details.extend([
                ("Block", f"#{block['index']}"),
                ("Block Hash", block["hash"][:28] + "..."),
                ("Nonce", str(block["nonce"])),
            ])
        for label, value in details:
            row = tk.Frame(card, bg=COLORS["bg_base"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, font=FONTS["body_bold"],
                     fg=COLORS["text_secondary"],
                     bg=COLORS["bg_base"],
                     width=10, anchor="e").pack(side="left")
            tk.Label(row, text=value, font=FONTS["mono"],
                     fg=COLORS["text_primary"],
                     bg=COLORS["bg_base"]).pack(side="left",
                                                padx=(PAD["sm"], 0))

        btn = tk.Button(receipt, text="Done \u2014 Next Voter",
                        font=FONTS["button_lg"],
                        bg=COLORS["accent"], fg="#FFFFFF",
                        activebackground=COLORS["accent_dim"],
                        relief="flat", cursor="hand2",
                        width=22, pady=10,
                        command=self._done)
        btn.pack(pady=PAD["xl"])
        make_hover_button(btn, COLORS["accent"], COLORS["accent_dim"])

    def _done(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._build_ui()
        self.app.reset_for_next_voter()

    def on_show(self, voter_id=None, **kwargs):
        self._voter_id = voter_id
        self.lbl_voter_badge.config(
            text=f"Authenticated: {voter_id}")
        self.btn_confirm.config(state="disabled",
                                bg=COLORS["bg_elevated"],
                                fg=COLORS["text_muted"],
                                cursor="arrow")
        self.lbl_selection.config(text="No candidate selected",
                                  fg=COLORS["text_muted"])
        self._load_candidates()
