"""Native widgets shared by the six pages."""
import tkinter as tk
from tkinter import ttk

from . import theme as t


def frame(parent, bg=None, **kwargs):
    return tk.Frame(parent, bg=bg or parent.cget("bg"), **kwargs)


def label(parent, text="", role="body", color=t.TEXT, **kwargs):
    return tk.Label(parent, text=text, font=parent.winfo_toplevel().fonts[role],
                    fg=color, bg=parent.cget("bg"), anchor="w", justify="left", **kwargs)


def rounded(canvas, x, y, right, bottom, radius, **kwargs):
    points = (x+radius,y, right-radius,y, right,y, right,y+radius,
              right,bottom-radius, right,bottom, right-radius,bottom,
              x+radius,bottom, x,bottom, x,bottom-radius, x,y+radius, x,y)
    return canvas.create_polygon(points, smooth=True, splinesteps=20, **kwargs)


class Card(tk.Canvas):
    def __init__(self, parent, bg=t.SURFACE, padding=20):
        super().__init__(parent, bg=parent.cget("bg"), highlightthickness=0)
        self.body = frame(self, bg, padx=padding, pady=padding)
        self.panel = self.create_window(7, 6, window=self.body, anchor="nw")
        self.bind("<Configure>", self._paint)
        self.body.bind("<Configure>", self._natural_size)
        self.body.bind("<Map>", self._natural_size)

    def _natural_size(self, _=None):
        size = self.body.winfo_reqheight() + 14
        if size != int(self.cget("height")):
            self.configure(height=size)

    def _paint(self, event):
        self.delete("shell")
        rounded(self, 1, 4, event.width-1, event.height-1, 15,
                fill=t.SHADOW, tags="shell")
        rounded(self, 1, 1, event.width-1, event.height-4, 15,
                fill=self.body.cget("bg"), outline=t.BORDER, tags="shell")
        self.tag_lower("shell")
        self.itemconfigure(self.panel, width=max(1, event.width-14),
                           height=max(1, event.height-14))


# Paths use a 20-unit grid and share one outline stroke.
ICONS = {
    "home": [(2,9,10,2,18,9), (4,8,4,18,8,18,8,12,12,12,12,18,16,18,16,8)],
    "scan": [(2,7,2,2,7,2), (13,2,18,2,18,7), (18,13,18,18,13,18),
             (7,18,2,18,2,13), (5,10,15,10)],
    "add": [(3,3,17,3,17,17,3,17,3,3), (6,10,14,10), (10,6,10,14)],
    "edit": [(10,3,3,3,3,17,17,17,17,10), (7,13,8,9,16,1,19,4,11,12,7,13)],
    "delete": [(2,5,18,5), (7,5,7,2,13,2,13,5), (4,5,5,18,15,18,16,5),
               (8,8,8,15), (12,8,12,15)],
    "list": [(2,6,10,2,18,6,10,10,2,6), (2,10,10,14,18,10), (2,14,10,18,18,14)],
    "dashboard": [(2,2,8,2,8,8,2,8,2,2), (12,2,18,2,18,8,12,8,12,2),
                  (2,12,8,12,8,18,2,18,2,12), (12,12,18,12,18,18,12,18,12,12)],
    "box": [(2,6,10,2,18,6,18,15,10,19,2,15,2,6,10,10,18,6), (10,10,10,19)],
    "tag": [(2,11,11,2,17,2,18,8,9,17,2,11), (14,5,15,5)],
    "book": [(10,5,6,3,2,3,2,16,6,16,10,18,14,16,18,16,18,3,14,3,10,5,10,18)],
    "person": [(7,6,8,3,12,3,13,6,12,9,8,9,7,6), (3,17,4,13,8,11,12,11,16,13,17,17,3,17)],
    "search": [(14,8,12,3,6,2,2,6,2,11,6,15,11,15,14,11,14,8), (12,14,18,19)],
    "image": [(2,3,18,3,18,17,2,17,2,3), (2,14,7,9,11,13,14,10,18,14)],
    "barcode": [(2,6,2,2,6,2), (14,2,18,2,18,6), (18,14,18,18,14,18),
                (6,18,2,18,2,14), (5,5,5,15), (8,5,8,15), (10,5,10,15),
                (12,5,12,15), (15,5,15,15)],
}


def draw_icon(canvas, name, x, y, size, color, tags=()):
    for path in ICONS[name]:
        coords = [origin + value * size / 20 for value, origin in
                  zip(path, (x, y) * (len(path)//2))]
        canvas.create_line(*coords, fill=color, width=max(1.4, size / 14),
                           capstyle="round", joinstyle="round", tags=tags)


def icon(parent, name, size=20, bg=None, color=t.PRIMARY):
    canvas = tk.Canvas(parent, width=size+4, height=size+4, bg=bg or parent.cget("bg"),
                       highlightthickness=0)
    draw_icon(canvas, name, 2, 2, size, color)
    return canvas


def section(parent, title, symbol):
    row = frame(parent)
    icon(row, symbol).pack(side="left", padx=(0, 8))
    label(row, title, "section").pack(side="left")
    row.pack(fill="x", pady=(0, 12))


class Button(tk.Canvas):
    palettes = {
        "primary": (t.PRIMARY, t.HOVER, t.PRESSED, t.WHITE),
        "secondary": (t.TINT, t.ACTIVE, t.ACCENT, t.TEXT),
        "danger": (t.DANGER, t.DANGER_HOVER, t.DANGER_PRESSED, t.WHITE),
        "nav": (t.SIDEBAR, t.SIDEBAR_HOVER, t.SIDEBAR_HOVER, t.WHITE),
    }

    def __init__(self, parent, text, command, kind="primary", symbol=None):
        self.font = parent.winfo_toplevel().fonts["nav" if kind == "nav" else "button"]
        super().__init__(parent, bg=parent.cget("bg"), highlightthickness=0, takefocus=1,
                         cursor="hand2", width=self.font.measure(text)+32+(28 if symbol else 0),
                         height=max(40, self.font.metrics("linespace")+16))
        self.text, self.command, self.kind, self.symbol = text, command, kind, symbol
        self.enabled, self.active, self.hover, self.down = True, False, False, False
        self.hover_job = self.press_job = None
        self.bind("<Configure>", self.paint)
        self.bind("<FocusIn>", self.paint)
        self.bind("<FocusOut>", self.paint)
        self.bind("<Enter>", self.enter)
        self.bind("<Leave>", self.leave)
        self.bind("<ButtonPress-1>", self.press)
        self.bind("<ButtonRelease-1>", self.release)
        self.bind("<Destroy>", self.cancel_feedback)
        for key in ("<Return>", "<space>"):
            self.bind(key, self.keyboard)

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.configure(takefocus=int(enabled), cursor="hand2" if enabled else "")
        self.paint()

    def cancel_feedback(self, _):
        for job in (self.hover_job, self.press_job):
            if job is not None:
                self.after_cancel(job)

    def enter(self, _):
        self.hover_job = self.after(120, self.show_hover)

    def show_hover(self):
        self.hover_job = None
        self.hover = True
        self.paint()

    def leave(self, _):
        if self.hover_job:
            self.after_cancel(self.hover_job)
            self.hover_job = None
        self.hover = False
        self.paint()

    def press(self, _):
        if self.enabled:
            self.focus_set()
            self.down = True
            self.paint()

    def release(self, event):
        invoke = self.down and 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height()
        self.down = False
        self.paint()
        if invoke:
            self.invoke()

    def keyboard(self, _):
        if self.enabled and not self.down:
            self.down = True
            self.paint()
            self.press_job = self.after(85, self.commit)
        return "break"

    def commit(self):
        self.press_job = None
        self.down = False
        self.paint()
        self.invoke()

    def invoke(self):
        if self.enabled:
            self.command()

    def paint(self, _=None):
        self.delete("all")
        base, hover, pressed, ink = self.palettes[self.kind]
        color = pressed if self.down else hover if self.hover else base
        if self.active:
            color, ink = (t.ACCENT if self.down or self.hover else t.ACTIVE), t.TEXT
        if not self.enabled:
            color, ink = t.DISABLED, t.MUTED
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        focused = self.focus_get() == self
        outline = (t.WHITE if self.kind == "nav" else t.FOCUS) if focused else ""
        rounded(self, 1, 1, w-1, h-1, 9, fill=color, outline=outline, width=2)
        show_icon = self.symbol and (self.kind == "nav" or w >= self.font.measure(self.text) + 44)
        width = self.font.measure(self.text) + (28 if show_icon else 0)
        x = 14 if self.kind == "nav" else (w-width)/2
        if show_icon:
            draw_icon(self, self.symbol, x, (h-18)/2, 18, ink)
            x += 28
        self.create_text(x, h/2, text=self.text, fill=ink, font=self.font, anchor="w")


def entry(parent, variable, **kwargs):
    return ttk.Entry(parent, textvariable=variable, style="App.TEntry",
                     font=parent.winfo_toplevel().fonts["body"], **kwargs)


class ProductTable(tk.Frame):
    columns = ("barcode", "name", "category", "price", "expiry_date")

    def __init__(self, parent):
        super().__init__(parent, bg=t.SURFACE, highlightthickness=1,
                         highlightbackground=t.BORDER)
        self.rows = {}
        self.stripes = {}
        self.hovered = ""
        self.tree = ttk.Treeview(self, columns=self.columns, show="headings",
                                 selectmode="browse", style="App.Treeview", height=5)
        for key, title, width in zip(self.columns,
                                      ("Barcode", "Product Name", "Category", "Price (VND)", "Expiry Date"),
                                      (130, 218, 110, 104, 108)):
            anchor = "e" if key == "price" else "w"
            self.tree.heading(key, text=title, anchor=anchor)
            self.tree.column(key, width=width, minwidth=65, anchor=anchor)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                               style="App.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.empty = label(self, "No products to display", color=t.MUTED, padx=16, pady=8)
        self.tree.tag_configure("hover", background=t.TINT)
        self.tree.tag_configure("stripe", background=t.SURFACE)
        self.tree.bind("<Motion>", lambda e: self.set_hover(self.tree.identify_row(e.y)))
        self.tree.bind("<Leave>", lambda _: self.set_hover(""))
        self.tree.bind("<FocusIn>", lambda _: self.configure(highlightbackground=t.FOCUS))
        self.tree.bind("<FocusOut>", lambda _: self.configure(highlightbackground=t.BORDER))

    def set_hover(self, row):
        if row != self.hovered:
            if self.hovered in self.rows:
                self.tree.item(self.hovered, tags=self.stripes[self.hovered])
            if row in self.rows:
                self.tree.item(row, tags=("hover",))
            self.hovered = row

    def load(self, products):
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        self.stripes.clear()
        self.hovered = ""
        for index, product in enumerate(products):
            values = [product[key] for key in self.columns]
            price = values[3]
            values[3] = f"{price:,}" if isinstance(price, int) else price
            tags = ("stripe",) if index % 2 else ()
            item = self.tree.insert("", "end", tags=tags,
                                    values=[v if v is not None else "—" for v in values])
            self.rows[item] = product
            self.stripes[item] = tags
        if self.rows:
            self.empty.place_forget()
        else:
            self.empty.place(relx=.5, rely=.5, anchor="center")

    def selected(self):
        selection = self.tree.selection()
        return self.rows.get(selection[0]) if selection else None


def confirm_delete(root, product):
    dialog = tk.Toplevel(root, bg=t.BG)
    dialog.fonts = root.fonts
    dialog.title("Confirm deletion")
    dialog.transient(root)
    dialog.resizable(False, False)
    body = frame(dialog, t.SURFACE, padx=24, pady=20)
    body.pack(fill="both", expand=True)
    section(body, "Delete this product?", "delete")
    label(body, product["name"], wraplength=360).pack(fill="x")
    label(body, product["barcode"], "caption", t.MUTED).pack(fill="x")
    label(body, "This removes the product from the database.", color=t.MUTED).pack(pady=(12, 20))
    result = False

    def accept():
        nonlocal result
        result = True
        dialog.destroy()

    actions = frame(body)
    actions.pack(fill="x")
    Button(actions, "Delete Product", accept, "danger").pack(side="right")
    cancel = Button(actions, "Cancel", dialog.destroy, "secondary")
    cancel.pack(side="right", padx=(0, 8))
    dialog.bind("<Escape>", lambda _: dialog.destroy())
    dialog.update_idletasks()
    x = root.winfo_rootx() + (root.winfo_width()-dialog.winfo_reqwidth())//2
    y = root.winfo_rooty() + (root.winfo_height()-dialog.winfo_reqheight())//2
    dialog.geometry(f"+{x}+{y}")
    dialog.wait_visibility()
    dialog.grab_set()
    cancel.focus_set()
    root.wait_window(dialog)
    return result
