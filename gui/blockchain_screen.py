"""
Blockchain Ledger Screen
Scrollable block list + inspector + chain-integrity badge
(Web-only feature ported into the desktop sidebar UI.)
"""
import tkinter as tk

from gui.theme import COLORS, FONTS, PAD, make_hover_button
from blockchain.chain import BlockchainLedger


class BlockchainScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._blocks = []
        self._block_rows = []
        self._selected_index = None
        self._build_ui()

    def _build_ui(self):
        # ── Header ─────────────────────────────────────────
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        inner = tk.Frame(header, bg=COLORS["bg_base"],
                         padx=PAD["xl"], pady=PAD["md"])
        inner.pack(fill="x")

        tk.Label(inner, text="Blockchain Ledger",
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

        # ── Integrity banner ───────────────────────────────
        self.banner_wrap = tk.Frame(self, bg=COLORS["bg_base"])
        self.banner_wrap.pack(fill="x")
        self.banner_inner = tk.Frame(self.banner_wrap,
                                     bg=COLORS["bg_base"],
                                     padx=PAD["xl"], pady=PAD["sm"])
        self.banner_inner.pack(fill="x")

        self.lbl_banner = tk.Label(self.banner_inner, text="",
                                   font=FONTS["body_bold"],
                                   bg=COLORS["bg_base"])
        self.lbl_banner.pack(side="left")

        self.lbl_counts = tk.Label(self.banner_inner, text="",
                                   font=FONTS["body"],
                                   fg=COLORS["text_secondary"],
                                   bg=COLORS["bg_base"])
        self.lbl_counts.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ── Split: block list + inspector ──────────────────
        content = tk.Frame(self, bg=COLORS["bg_deep"])
        content.pack(fill="both", expand=True,
                     padx=PAD["xl"], pady=PAD["md"])
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=4)
        content.rowconfigure(0, weight=1)

        # Left: scrollable block list
        left_b = tk.Frame(content, bg=COLORS["border"])
        left_b.grid(row=0, column=0, sticky="nsew", padx=(0, PAD["xs"]))
        left = tk.Frame(left_b, bg=COLORS["bg_base"])
        left.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Label(left, text="BLOCK CHAIN",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w",
                                            padx=PAD["md"],
                                            pady=(PAD["sm"], 0))

        list_wrap = tk.Frame(left, bg=COLORS["bg_base"])
        list_wrap.pack(fill="both", expand=True,
                       padx=PAD["sm"], pady=PAD["sm"])

        self.canvas = tk.Canvas(list_wrap, bg=COLORS["bg_base"],
                                highlightthickness=0)
        self.scroll = tk.Scrollbar(list_wrap, orient="vertical",
                                   command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.list_frame = tk.Frame(self.canvas, bg=COLORS["bg_base"])
        self.canvas.create_window((0, 0), window=self.list_frame,
                                  anchor="nw", tags="list")
        self.list_frame.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")))
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure("list", width=e.width))
        self.canvas.bind(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(
                int(-e.delta / 120), "units"))

        # Right: block inspector
        right_b = tk.Frame(content, bg=COLORS["border"])
        right_b.grid(row=0, column=1, sticky="nsew", padx=(PAD["xs"], 0))
        right = tk.Frame(right_b, bg=COLORS["bg_base"])
        right.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Label(right, text="BLOCK INSPECTOR",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(anchor="w",
                                            padx=PAD["md"],
                                            pady=(PAD["sm"], 0))

        self.detail_frame = tk.Frame(right, bg=COLORS["bg_base"],
                                     padx=PAD["md"], pady=PAD["sm"])
        self.detail_frame.pack(fill="both", expand=True)

        tk.Label(self.detail_frame,
                 text="Select a block to inspect",
                 font=FONTS["body"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(pady=PAD["xl"])

    # ── Data ───────────────────────────────────────────────

    def _reload(self):
        ledger = BlockchainLedger(self.app.db)
        ledger.ensure_genesis()
        self._blocks = ledger.get_all_blocks()
        chain_valid, bad_idx = ledger.verify_chain()

        # Banner
        if chain_valid:
            self.lbl_banner.config(
                text="\u2713  Chain Integrity: VERIFIED",
                fg=COLORS["success"])
        else:
            self.lbl_banner.config(
                text=f"\u2717  Chain COMPROMISED at #{bad_idx}",
                fg=COLORS["error"])
        total = len(self._blocks)
        self.lbl_counts.config(
            text=f"Total: {total}    Vote blocks: {max(total - 1, 0)}    "
                 f"Algorithm: SHA-256 + PoW")

        # Clear list
        for w in self._block_rows:
            w.destroy()
        self._block_rows = []

        # Newest first
        for b in reversed(self._blocks):
            row = self._make_block_row(b, is_genesis=(b["index"] == 0))
            row.pack(fill="x", pady=(0, 4))
            self._block_rows.append(row)

        # Reset inspector
        for w in self.detail_frame.winfo_children():
            w.destroy()
        tk.Label(self.detail_frame,
                 text="Select a block to inspect",
                 font=FONTS["body"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(pady=PAD["xl"])
        self._selected_index = None

    def _make_block_row(self, block, is_genesis):
        accent = COLORS["success"] if is_genesis else COLORS["accent"]

        outer = tk.Frame(self.list_frame, bg=COLORS["border"], cursor="hand2")
        card = tk.Frame(outer, bg=COLORS["bg_elevated"],
                        padx=PAD["md"], pady=PAD["sm"])
        card.pack(fill="x", padx=1, pady=1)

        tk.Frame(card, bg=accent, height=2).pack(fill="x",
                                                  pady=(0, PAD["xs"]))

        top = tk.Frame(card, bg=COLORS["bg_elevated"])
        top.pack(fill="x")

        tk.Label(top, text=f"#{block['index']}",
                 font=FONTS["mono_lg"], fg=accent,
                 bg=COLORS["bg_elevated"]).pack(side="left")

        tag = "GENESIS" if is_genesis else "VOTE"
        tk.Label(top, text=tag,
                 font=FONTS["status"], fg=accent,
                 bg=COLORS["bg_elevated"]).pack(side="left",
                                                 padx=(PAD["sm"], 0))
        tk.Label(top, text=block["booth_id"],
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_elevated"]).pack(side="right")

        tk.Label(card,
                 text=f"Hash:  {block['hash'][:40]}...",
                 font=FONTS["mono_sm"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_elevated"], anchor="w").pack(anchor="w",
                                                             pady=(4, 0))
        tk.Label(card, text=f"Time:  {block['timestamp'][:19]}",
                 font=FONTS["small"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_elevated"], anchor="w").pack(anchor="w")

        def on_click(_e, b=block):
            self._inspect(b)

        for w in (outer, card, top) + tuple(card.winfo_children()):
            w.bind("<Button-1>", on_click)

        return outer

    def _inspect(self, block):
        self._selected_index = block["index"]
        for w in self.detail_frame.winfo_children():
            w.destroy()

        is_genesis = block["index"] == 0
        if is_genesis:
            integrity_ok = block["prev_hash"] == "0" * 64
        else:
            prev = next((x for x in self._blocks
                         if x["index"] == block["index"] - 1), None)
            integrity_ok = bool(prev and block["prev_hash"] == prev["hash"])

        accent = COLORS["success"] if is_genesis else COLORS["accent"]

        head = tk.Frame(self.detail_frame, bg=COLORS["bg_base"])
        head.pack(anchor="w", pady=(PAD["sm"], PAD["md"]))
        tk.Label(head, text=f"Block #{block['index']}",
                 font=FONTS["display_bold"], fg=accent,
                 bg=COLORS["bg_base"]).pack(side="left")
        tk.Label(head,
                 text=("GENESIS BLOCK" if is_genesis else "VOTE BLOCK"),
                 font=FONTS["status"], fg=accent,
                 bg=COLORS["bg_base"]).pack(side="left",
                                            padx=(PAD["md"], 0))

        def row(label, value, mono=False, wrap=False):
            r = tk.Frame(self.detail_frame, bg=COLORS["bg_base"])
            r.pack(fill="x", pady=2)
            tk.Label(r, text=label, font=FONTS["small_bold"],
                     fg=COLORS["text_muted"],
                     bg=COLORS["bg_base"], width=14,
                     anchor="w").pack(side="left")
            font = FONTS["mono_sm"] if mono else FONTS["body"]
            lbl = tk.Label(r, text=value, font=font,
                           fg=COLORS["text_primary"],
                           bg=COLORS["bg_base"], anchor="w",
                           justify="left")
            if wrap:
                lbl.configure(wraplength=380)
            lbl.pack(side="left", fill="x", expand=True)

        row("Booth ID",      block["booth_id"])
        row("Timestamp",     block["timestamp"])
        row("Vote Hash",     block["vote_hash"], mono=True, wrap=True)
        row("Previous Hash", block["prev_hash"], mono=True, wrap=True)
        row("Block Hash",    block["hash"], mono=True, wrap=True)
        row("Nonce (PoW)",   str(block["nonce"]))

        integ_row = tk.Frame(self.detail_frame, bg=COLORS["bg_base"])
        integ_row.pack(fill="x", pady=(PAD["sm"], 0))
        tk.Label(integ_row, text="Integrity", font=FONTS["small_bold"],
                 fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"], width=14,
                 anchor="w").pack(side="left")
        if integrity_ok:
            tk.Label(integ_row, text="\u2713  Valid link",
                     font=FONTS["body_bold"], fg=COLORS["success"],
                     bg=COLORS["bg_base"]).pack(side="left")
        else:
            tk.Label(integ_row, text="\u2717  Tampered",
                     font=FONTS["body_bold"], fg=COLORS["error"],
                     bg=COLORS["bg_base"]).pack(side="left")

    # ── Lifecycle ──────────────────────────────────────────

    def on_show(self, **_kwargs):
        self.app.set_status("Blockchain Ledger")
        self._reload()
