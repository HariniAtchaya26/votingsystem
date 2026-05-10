"""
Biometric Voting System - Main Application Shell
Modern sidebar layout with role-based navigation
"""
import tkinter as tk
from config.settings import APP_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT
from gui.theme import (COLORS, FONTS, PAD, SIDEBAR_WIDTH,
                       make_hover_button, ScrollableFrame)


class VotingApp(tk.Tk):
    def __init__(self, db, crypto, face_capture, face_encoder,
                 fp_capture, fp_matcher, r307_sensor=None):
        super().__init__()

        self.db = db
        self.crypto = crypto
        self.face_capture = face_capture
        self.face_encoder = face_encoder
        self.fp_capture = fp_capture
        self.fp_matcher = fp_matcher
        self.r307 = r307_sensor

        # ── Window Setup ──────────────────────────────────────
        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(1050, 700)
        self.configure(bg=COLORS["bg_deep"])

        # Center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() - WINDOW_WIDTH) // 2
        y = (self.winfo_screenheight() - WINDOW_HEIGHT) // 2
        self.geometry(f"+{x}+{y}")

        # ── Bottom status bar (pack first so it stays at bottom) ──
        self.bottom_bar = tk.Frame(self, bg=COLORS["bg_base"], height=28)
        self.bottom_bar.pack(fill="x", side="bottom")
        self.bottom_bar.pack_propagate(False)

        tk.Frame(self.bottom_bar, bg=COLORS["border"], height=1).pack(fill="x")

        tk.Label(self.bottom_bar, text="Biometric Voting System v1.0",
                 font=FONTS["small"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(side="left", padx=12)

        self.lbl_status_bar = tk.Label(
            self.bottom_bar, text="Ready",
            font=FONTS["small"], fg=COLORS["accent"],
            bg=COLORS["bg_base"])
        self.lbl_status_bar.pack(side="right", padx=12)

        # ── Main layout frame ─────────────────────────────────
        self.main_frame = tk.Frame(self, bg=COLORS["bg_deep"])
        self.main_frame.pack(fill="both", expand=True)

        # Sidebar (hidden until login)
        self.sidebar = tk.Frame(self.main_frame, bg=COLORS["sidebar_bg"],
                                width=SIDEBAR_WIDTH)
        self.sidebar.pack_propagate(False)
        self._sidebar_visible = False
        self._nav_items = {}
        self._active_nav = None

        # Screen container
        self.container = tk.Frame(self.main_frame, bg=COLORS["bg_deep"])
        self.container.pack(side="left", fill="both", expand=True)

        # ── State ─────────────────────────────────────────────
        self.screens = {}
        self.current_screen = None
        self.current_voter_id = None
        self.current_officer = None
        self.current_booth_id = None

    # ── Sidebar ───────────────────────────────────────────────

    def _build_sidebar(self, role):
        """Build sidebar navigation for the given role."""
        for widget in self.sidebar.winfo_children():
            widget.destroy()
        self._nav_items.clear()
        self._active_nav = None

        bg = COLORS["sidebar_bg"]

        # ── Logo area ─────────────────────────────────────────
        logo_frame = tk.Frame(self.sidebar, bg=bg, padx=20, pady=20)
        logo_frame.pack(fill="x")

        tk.Label(logo_frame, text="\u2B21",
                 font=("Segoe UI", 28), fg=COLORS["sidebar_accent"],
                 bg=bg).pack(anchor="w")

        tk.Label(logo_frame, text="ELECTION",
                 font=("Bahnschrift SemiBold", 15),
                 fg=COLORS["text_on_dark"], bg=bg).pack(anchor="w")
        tk.Label(logo_frame, text="COMMISSION",
                 font=("Bahnschrift Light", 12),
                 fg=COLORS["sidebar_text"], bg=bg).pack(anchor="w")

        tk.Frame(self.sidebar, bg=COLORS["sidebar_separator"],
                 height=1).pack(fill="x", padx=16, pady=(4, 12))

        # ── Bottom-pinned region (packed first so it stays at bottom) ──
        # Pack order: logo → [bottom user+sensor] → scrollable nav (expands).
        self._sidebar_bottom = tk.Frame(self.sidebar, bg=COLORS["sidebar_bg"])
        self._sidebar_bottom.pack(side="bottom", fill="x")

        # ── Scrollable middle region for nav items ─────────────
        self._sidebar_nav = ScrollableFrame(self.sidebar,
                                            bg=COLORS["sidebar_bg"])
        self._sidebar_nav.pack(side="top", fill="both", expand=True)

        # ── Navigation items ──────────────────────────────────
        from config.constants import ROLE_REGISTRATION_OFFICER

        if role == ROLE_REGISTRATION_OFFICER:
            self._add_nav_section("MAIN")
            self._add_nav_item("dashboard", "Dashboard", "reg_dashboard")
            self._add_nav_item("register", "Register Voter", "registration")
            self._add_nav_item("booths", "Register Booth", "booth_registration")
            self._add_nav_item("voters", "All Voters", "voter_list")

            self._add_nav_section("VOTING")
            self._add_nav_item("voting", "Vote Casting", "booth_login")
            self._add_nav_item("candidates", "Candidates", "candidates")

            self._add_nav_section("MONITORING")
            self._add_nav_item("booth_stats", "Booth Statistics", "booth_stats")
            self._add_nav_item("blockchain", "Blockchain", "blockchain")
        else:
            self._add_nav_section("MAIN")
            self._add_nav_item("dashboard", "Dashboard", "count_dashboard")
            self._add_nav_item("results", "Election Results", "results")

            self._add_nav_section("MONITORING")
            self._add_nav_item("booth_stats", "Booth Statistics", "booth_stats")
            self._add_nav_item("blockchain", "Blockchain", "blockchain")

        # ── Sensor badge ──────────────────────────────────────
        sensor_frame = tk.Frame(self._sidebar_bottom,
                                bg=COLORS["sidebar_badge"],
                                padx=14, pady=8)
        sensor_frame.pack(fill="x", padx=12, pady=(8, 8))

        self.lbl_sensor = tk.Label(sensor_frame, text="",
                                   font=FONTS["small"],
                                   bg=COLORS["sidebar_badge"])
        self.lbl_sensor.pack(anchor="w")
        self._update_sensor_status()

        # ── Separator ─────────────────────────────────────────
        tk.Frame(self._sidebar_bottom, bg=COLORS["sidebar_separator"],
                 height=1).pack(fill="x", padx=16, pady=4)

        # ── User info ─────────────────────────────────────────
        user_frame = tk.Frame(self._sidebar_bottom, bg=bg,
                              padx=20, pady=16)
        user_frame.pack(fill="x")

        officer = self.current_officer
        if officer:
            name = officer["full_name"]
            initials = "".join(w[0].upper() for w in name.split()[:2])

            info_row = tk.Frame(user_frame, bg=bg)
            info_row.pack(fill="x")

            avatar = tk.Canvas(info_row, width=36, height=36, bg=bg,
                               highlightthickness=0)
            avatar.create_oval(2, 2, 34, 34,
                               fill=COLORS["sidebar_accent"], outline="")
            avatar.create_text(18, 18, text=initials,
                               font=("Bahnschrift SemiBold", 11),
                               fill=COLORS["sidebar_bg"])
            avatar.pack(side="left", padx=(0, 12))

            name_frame = tk.Frame(info_row, bg=bg)
            name_frame.pack(side="left", fill="x", expand=True)

            tk.Label(name_frame, text=name,
                     font=FONTS["body_bold"],
                     fg=COLORS["text_on_dark"], bg=bg).pack(anchor="w")

            role_display = ("Registration" if role == ROLE_REGISTRATION_OFFICER
                            else "Counting")
            tk.Label(name_frame, text=f"{role_display} Officer",
                     font=FONTS["small"],
                     fg=COLORS["sidebar_text"], bg=bg).pack(anchor="w")

        btn_logout = tk.Button(user_frame, text="Sign Out",
                               font=FONTS["button"],
                               bg=COLORS["sidebar_badge"],
                               fg=COLORS["sidebar_text"],
                               activebackground=COLORS["sidebar_hover"],
                               activeforeground=COLORS["text_on_dark"],
                               relief="flat", cursor="hand2",
                               command=self.logout)
        btn_logout.pack(fill="x", pady=(12, 0), ipady=4)
        make_hover_button(btn_logout, COLORS["sidebar_badge"],
                          COLORS["sidebar_hover"])

    def _add_nav_section(self, label):
        bg = COLORS["sidebar_bg"]
        parent = self._sidebar_nav.body
        lbl = tk.Label(parent, text=label,
                       font=FONTS["sidebar_label"],
                       fg=COLORS["sidebar_text"], bg=bg,
                       padx=24)
        lbl.pack(anchor="w", pady=(12, 4))

    def _add_nav_item(self, key, label, target_screen):
        bg = COLORS["sidebar_bg"]
        parent = self._sidebar_nav.body

        item_frame = tk.Frame(parent, bg=bg, cursor="hand2")
        item_frame.pack(fill="x")

        bar = tk.Frame(item_frame, bg=bg, width=3)
        bar.pack(side="left", fill="y")

        lbl = tk.Label(item_frame, text=f"  {label}",
                       font=FONTS["sidebar"],
                       fg=COLORS["sidebar_text"], bg=bg,
                       padx=18, pady=10, anchor="w")
        lbl.pack(fill="x")

        self._nav_items[key] = {
            "frame": item_frame, "bar": bar,
            "label": lbl, "target": target_screen,
        }

        def on_click(e, t=target_screen):
            self.show_screen(t)

        item_frame.bind("<Button-1>", on_click)
        lbl.bind("<Button-1>", on_click)

        def on_enter(e, f=item_frame, l=lbl, k=key):
            if self._active_nav != k:
                f.config(bg=COLORS["sidebar_hover"])
                l.config(bg=COLORS["sidebar_hover"])

        def on_leave(e, f=item_frame, l=lbl, k=key):
            if self._active_nav != k:
                f.config(bg=bg)
                l.config(bg=bg)

        item_frame.bind("<Enter>", on_enter)
        item_frame.bind("<Leave>", on_leave)
        lbl.bind("<Enter>", on_enter)
        lbl.bind("<Leave>", on_leave)

    def _set_active_nav(self, screen_name):
        screen_to_nav = {
            "reg_dashboard": "dashboard",
            "registration": "register",
            "booth_registration": "booths",
            "voter_list": "voters",
            "booth_login": "voting",
            "verification": "voting",
            "authentication": "voting",
            "voting": "voting",
            "candidates": "candidates",
            "count_dashboard": "dashboard",
            "results": "results",
            "booth_stats": "booth_stats",
            "blockchain": "blockchain",
        }

        target_key = screen_to_nav.get(screen_name)
        bg = COLORS["sidebar_bg"]

        for key, item in self._nav_items.items():
            item["frame"].config(bg=bg)
            item["bar"].config(bg=bg)
            item["label"].config(fg=COLORS["sidebar_text"], bg=bg)

        if target_key and target_key in self._nav_items:
            item = self._nav_items[target_key]
            item["frame"].config(bg=COLORS["sidebar_active"])
            item["bar"].config(bg=COLORS["sidebar_accent"])
            item["label"].config(fg=COLORS["sidebar_text_active"],
                                 bg=COLORS["sidebar_active"])
            self._active_nav = target_key
        else:
            self._active_nav = None

    def _show_sidebar(self):
        if not self._sidebar_visible:
            self.sidebar.pack(side="left", fill="y", before=self.container)
            self._sidebar_visible = True

    def _hide_sidebar(self):
        if self._sidebar_visible:
            self.sidebar.pack_forget()
            self._sidebar_visible = False

    def _update_sensor_status(self):
        if not hasattr(self, "lbl_sensor"):
            return
        if self.r307 and self.r307.is_connected():
            port = self.r307.port or "USB"
            self.lbl_sensor.config(text=f"\u25CF  R307 on {port}",
                                   fg="#86EFAC")
        else:
            self.lbl_sensor.config(text="\u25CF  Simulation Mode",
                                   fg=COLORS["warning"])

    # ── Screen Management ─────────────────────────────────────

    def register_screen(self, name, screen_class):
        frame = screen_class(self.container, self)
        self.screens[name] = frame
        frame.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_screen(self, name, **kwargs):
        if name not in self.screens:
            return

        # Notify current screen it's being hidden (cleanup resources)
        if self.current_screen and self.current_screen in self.screens:
            current = self.screens[self.current_screen]
            if hasattr(current, "on_hide"):
                current.on_hide()

        # Handle sidebar visibility
        if name == "login":
            self._hide_sidebar()
        else:
            if not self._sidebar_visible and self.current_officer:
                self._build_sidebar(self.current_officer["role"])
                self._show_sidebar()
            self._set_active_nav(name)

        screen = self.screens[name]
        if hasattr(screen, "on_show"):
            screen.on_show(**kwargs)
        screen.tkraise()
        self.current_screen = name

    def set_status(self, text, color=None):
        color = color or COLORS["accent"]
        self.lbl_status_bar.config(text=text, fg=color)

    def reset_for_next_voter(self):
        self.current_voter_id = None
        if self.current_booth_id:
            self.set_status(
                f"Voting Session  \u00B7  Booth: {self.current_booth_id}",
                COLORS["success"])
            self.show_screen("verification")
        else:
            self.set_status("Ready")
            self.show_screen("reg_dashboard")

    def logout(self):
        self.current_officer = None
        self.current_booth_id = None
        self.current_voter_id = None
        self._hide_sidebar()
        self.set_status("Ready")
        self.show_screen("login")

    def on_close(self):
        if self.face_capture:
            self.face_capture.stop_webcam()
        if self.r307:
            self.r307.disconnect()
        self.db.close()
        self.destroy()
