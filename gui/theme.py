"""
Biometric Voting System — Modern Theme
Dark sidebar + clean content area with civic authority aesthetic

Typography: Bahnschrift (headings) + Segoe UI (body) + Cascadia Code (mono)
Palette: Dark navy sidebar, gold accents, deep teal primary actions
"""
import tkinter as tk

# ── Color Palette ─────────────────────────────────────────────

COLORS = {
    # Sidebar
    "sidebar_bg":           "#0E1018",
    "sidebar_hover":        "#181C28",
    "sidebar_active":       "#1C2132",
    "sidebar_accent":       "#C9A84C",
    "sidebar_text":         "#7A7F95",
    "sidebar_text_active":  "#FFFFFF",
    "sidebar_separator":    "#1D2133",
    "sidebar_badge":        "#1A1E2C",

    # Content backgrounds
    "bg_deep":      "#F3F4F8",
    "bg_base":      "#FFFFFF",
    "bg_surface":   "#FFFFFF",
    "bg_elevated":  "#F7F8FA",
    "bg_hover":     "#EEF0F4",

    # Header
    "bg_header":    "#FFFFFF",

    # Primary (deep teal)
    "accent":       "#0F766E",
    "accent_dim":   "#0D635C",
    "accent_glow":  "#14B8A6",
    "accent_light": "#E2F5F3",

    # Semantic
    "success":      "#10B981",
    "success_dim":  "#059669",
    "success_light": "#ECFDF5",
    "error":        "#EF4444",
    "error_dim":    "#DC2626",
    "error_light":  "#FEF2F2",
    "warning":      "#F59E0B",
    "warning_dim":  "#D97706",
    "warning_light": "#FFFBEB",

    # Text
    "text_primary":     "#111827",
    "text_secondary":   "#6B7280",
    "text_muted":       "#9CA3AF",
    "text_on_dark":     "#FFFFFF",
    "text_on_dark_sec": "#94A3B8",

    # Borders
    "border":        "#E2E4E9",
    "border_accent": "#0F766E",
    "border_light":  "#F3F4F6",

    # Input
    "input_bg":     "#FFFFFF",
    "input_border": "#D1D5DB",
    "input_focus":  "#0F766E",
    "overlay":      "#000000",
}

# ── Typography ────────────────────────────────────────────────

FONTS = {
    "display":       ("Bahnschrift Light", 28),
    "display_bold":  ("Bahnschrift SemiBold", 26),
    "title":         ("Bahnschrift SemiBold", 18),
    "heading":       ("Bahnschrift SemiBold", 14),
    "heading_sm":    ("Bahnschrift SemiBold", 12),
    "body":          ("Segoe UI", 11),
    "body_bold":     ("Segoe UI Semibold", 11),
    "small":         ("Segoe UI", 10),
    "small_bold":    ("Segoe UI Semibold", 10),
    "button":        ("Bahnschrift SemiBold", 11),
    "button_lg":     ("Bahnschrift SemiBold", 13),
    "mono":          ("Cascadia Code", 11),
    "mono_sm":       ("Cascadia Code", 9),
    "mono_lg":       ("Cascadia Code", 14),
    "status":        ("Segoe UI Semibold", 9),
    "sidebar":       ("Segoe UI Semibold", 11),
    "sidebar_label": ("Segoe UI", 9),
    "sidebar_title": ("Bahnschrift Light", 13),
}

# ── Spacing ───────────────────────────────────────────────────

PAD = {
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
    "xl": 32,
    "xxl": 48,
}

# ── Sidebar Config ────────────────────────────────────────────

SIDEBAR_WIDTH = 250

# ── Widget Helpers ────────────────────────────────────────────


def make_hover_button(btn, normal_bg, hover_bg, active_bg=None):
    """Bind hover/active effects to a tk.Button."""
    active_bg = active_bg or hover_bg
    btn.bind("<Enter>", lambda e: btn.config(bg=hover_bg))
    btn.bind("<Leave>", lambda e: btn.config(bg=normal_bg))
    btn.bind("<ButtonPress-1>", lambda e: btn.config(bg=active_bg))
    btn.bind("<ButtonRelease-1>", lambda e: btn.config(bg=hover_bg))


def create_card(parent, bg=None, border_color=None, padx=20, pady=16):
    """Create a card with a subtle border."""
    bg = bg or COLORS["bg_surface"]
    border_color = border_color or COLORS["border"]
    outer = tk.Frame(parent, bg=border_color, highlightthickness=0)
    inner = tk.Frame(outer, bg=bg, padx=padx, pady=pady)
    inner.pack(fill="both", expand=True, padx=1, pady=1)
    inner._card_outer = outer
    return outer, inner


def create_separator(parent, color=None):
    """Create a thin horizontal line."""
    color = color or COLORS["border"]
    return tk.Frame(parent, bg=color, height=1)


def create_status_dot(parent, color, size=10):
    """Create a colored status indicator dot."""
    c = tk.Canvas(parent, width=size, height=size,
                  bg=parent.cget("bg"), highlightthickness=0)
    c.create_oval(1, 1, size - 1, size - 1, fill=color, outline="")
    return c


def create_accent_button(parent, text, command, color=None, width=20):
    """Create a styled accent button."""
    color = color or COLORS["accent"]
    btn = tk.Button(parent, text=text, command=command,
                    font=FONTS["button_lg"],
                    bg=color, fg="#FFFFFF",
                    activebackground=COLORS["accent_dim"],
                    activeforeground="#FFFFFF",
                    relief="flat", cursor="hand2",
                    width=width, pady=10,
                    borderwidth=0)
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    hover = f"#{max(r - 20, 0):02x}{max(g - 20, 0):02x}{max(b - 20, 0):02x}"
    make_hover_button(btn, color, hover)
    return btn


class ScrollableFrame(tk.Frame):
    """Vertical scroll wrapper.  Use `.body` as the parent for content.

    Mouse-wheel binds activate when the cursor enters the widget so multiple
    scroll regions on the same screen don't fight each other.
    """

    def __init__(self, parent, bg=None, **kwargs):
        bg = bg or COLORS["bg_deep"]
        super().__init__(parent, bg=bg, **kwargs)

        self._canvas = tk.Canvas(self, bg=bg, highlightthickness=0,
                                 borderwidth=0)
        self._scroll = tk.Scrollbar(self, orient="vertical",
                                    command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._scroll.set)
        self._scroll.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self.body = tk.Frame(self._canvas, bg=bg)
        self._win = self._canvas.create_window((0, 0), window=self.body,
                                                anchor="nw")

        self.body.bind(
            "<Configure>",
            lambda _e: self._canvas.configure(
                scrollregion=self._canvas.bbox("all")))
        self._canvas.bind(
            "<Configure>",
            lambda e: self._canvas.itemconfigure(self._win, width=e.width))

        # Wheel binding only while the cursor is over us, so other scrolls
        # on the same screen aren't affected.
        self.bind("<Enter>", lambda _e: self._bind_wheel())
        self.bind("<Leave>", lambda _e: self._unbind_wheel())

    def _on_wheel(self, event):
        self._canvas.yview_scroll(int(-event.delta / 120), "units")

    def _bind_wheel(self):
        self.bind_all("<MouseWheel>", self._on_wheel)

    def _unbind_wheel(self):
        self.unbind_all("<MouseWheel>")


def create_entry(parent, width=30, font=None, **kwargs):
    """Create a styled entry field."""
    font = font or FONTS["body"]
    entry = tk.Entry(parent, width=width, font=font,
                     bg=COLORS["input_bg"],
                     fg=COLORS["text_primary"],
                     insertbackground=COLORS["accent"],
                     selectbackground=COLORS["accent"],
                     selectforeground="#FFFFFF",
                     relief="flat",
                     highlightthickness=1,
                     highlightcolor=COLORS["input_focus"],
                     highlightbackground=COLORS["input_border"],
                     **kwargs)
    return entry
