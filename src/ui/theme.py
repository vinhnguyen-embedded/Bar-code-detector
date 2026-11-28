"""Shared colors, typography and ttk styles."""
import tkinter.font as tkfont
from tkinter import ttk

BG = "#EFF3F8"
SURFACE = "#F8FAFD"
WHITE = "#FFFFFF"
SIDEBAR = "#516E87"
SIDEBAR_HOVER = "#44627C"
ACTIVE = "#CCE1EF"
PRIMARY = "#386F8D"
HOVER = "#30647F"
PRESSED = "#28546D"
ACCENT = "#B9DAE9"
BORDER = "#DCE4ED"
TEXT = "#2C3C55"
MUTED = "#566A81"
SUCCESS = "#306D55"
DANGER = "#A13D49"
DANGER_HOVER = "#8C3340"
DANGER_PRESSED = "#792D38"
TINT = "#E8F0F8"
HERO = "#E5F0FA"
SHADOW = "#E2E9F2"
FOCUS = "#286A94"
DISABLED = "#E7EDF3"
ILLUSTRATION = ("#D1E6F5", "#C0D9EA", "#A3C5DA", "#6C8CA6", "#89CEDF")


def setup(root):
    families = set(tkfont.families(root))
    family = "Segoe UI" if "Segoe UI" in families else "TkDefaultFont"
    if family == "TkDefaultFont":
        family = tkfont.nametofont(family).actual("family")
    medium = "Segoe UI Semibold" if "Segoe UI Semibold" in families else family
    roles = {
        "title": (24, True), "hero": (20, True), "section": (16, True),
        "value": (22, False), "body": (14, False), "button": (14, True),
        "nav": (14, False), "field": (13, False), "caption": (12, False),
    }
    root.fonts = {
        name: tkfont.Font(root, family=medium if strong else family,
                          size=round(size * .75),
                          weight="bold" if strong and medium == family else "normal")
        for name, (size, strong) in roles.items()
    }
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("App.TEntry", foreground=TEXT, fieldbackground=WHITE,
                    bordercolor=BORDER, lightcolor=WHITE, darkcolor=WHITE,
                    padding=(10, 8), insertcolor=TEXT)
    style.map("App.TEntry", bordercolor=[("focus", FOCUS)],
              fieldbackground=[("disabled", DISABLED), ("readonly", TINT)])
    style.configure("App.Treeview", rowheight=max(40, root.fonts["field"].metrics("linespace") + 18),
                    background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                    font=root.fonts["field"], borderwidth=0)
    style.map("App.Treeview", background=[("selected", ACTIVE)],
              foreground=[("selected", TEXT)])
    style.configure("App.Treeview.Heading", background=TINT, foreground=TEXT,
                    font=root.fonts["button"], padding=(8, 10), relief="flat")
    style.map("App.Treeview.Heading", background=[("active", TINT)])
    style.configure("App.Vertical.TScrollbar", background=ACCENT,
                    troughcolor=TINT, bordercolor=TINT, arrowsize=12,
                    lightcolor=ACCENT, darkcolor=ACCENT, arrowcolor=TEXT)
    style.configure("App.Horizontal.TProgressbar", troughcolor=TINT,
                    background=PRIMARY, bordercolor=TINT, lightcolor=PRIMARY,
                    darkcolor=PRIMARY, thickness=4)
