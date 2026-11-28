import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path

import cv2
import numpy as np
import base64
import sqlite3
import ctypes
import sys
from concurrent.futures import ThreadPoolExecutor

from ui import theme as t
from ui.components import Button, Card, ProductTable, confirm_delete, draw_icon, entry, frame, icon, label, section

from detector import detect_barcode
from decoder import decode_barcode

from database import (
    init_db,
    add_product,
    get_product_by_barcode,
    get_all_products,
    update_product,
    delete_product
)


# =========================================================
# PROJECT PATH
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

LOGO_PATH = BASE_DIR / "assets" / "hcmut_logo.jpg"


# =========================================================
# BARCODE PROCESSING
# =========================================================

def process_barcode_image(image_path):

    image = cv2.imread(image_path)

    if image is None:

        return (
            None,
            None,
            None,
            "Cannot open image."
        )

    # =====================================================
    # DETECT
    # =====================================================

    box, _ = detect_barcode(
        image
    )

    if box is None:

        return (
            None,
            None,
            image,
            "Barcode was not detected."
        )

    # =====================================================
    # DECODE
    # =====================================================

    data, barcode_type, _ = decode_barcode(
        image,
        box
    )

    # =====================================================
    # DRAW BOUNDING BOX
    # =====================================================

    draw_box = box.astype(
        np.int32
    )

    cv2.drawContours(
        image,
        [draw_box],
        -1,
        (0, 255, 0),
        3
    )

    if data is None:

        return (
            None,
            None,
            image,
            "Barcode was detected but could not be decoded."
        )

    # =====================================================
    # WRITE BARCODE ON IMAGE
    # =====================================================

    top_left = box[1]

    text_position = (
        int(top_left[0]),
        max(
            20,
            int(top_left[1]) - 10
        )
    )

    cv2.putText(
        image,
        f"{barcode_type}: {data}",
        text_position,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

    return (
        data,
        barcode_type,
        image,
        None
    )



FIELDS = (
    ("barcode", "Barcode"), ("name", "Product name"), ("category", "Category"),
    ("price", "Price (VND)"), ("expiry_date", "Expiry date"),
)
MEMBERS = ("Nguyễn Quang Vinh", "Huỳnh Tấn Hòa", "Bùi Tấn Hợp", "Đoàn Thành Đạt")


def photo_image(parent, image, width, height):
    h, w = image.shape[:2]
    scale = min(width / w, height / h, 1)
    resized = cv2.resize(image, (max(1, int(w*scale)), max(1, int(h*scale))),
                         interpolation=cv2.INTER_AREA)
    ok, encoded = cv2.imencode(".png", resized)
    return tk.PhotoImage(master=parent, data=base64.b64encode(encoded)) if ok else None


def price_text(price):
    return f"{price:,} VND" if isinstance(price, int) else price


def draw_scanner(canvas):
    """Small profile illustration in the same cool palette as the hero."""
    a, b, c, d, beam = t.ILLUSTRATION
    canvas.create_oval(28, 2, 238, 189, fill=a, outline="")
    canvas.create_oval(17, 147, 255, 174, fill=b, outline="")
    canvas.create_polygon(28,94, 92,73, 151,93, 90,116, fill=t.WHITE)
    canvas.create_polygon(28,94, 90,116, 90,167, 28,144, fill=c)
    canvas.create_polygon(90,116, 151,93, 151,143, 90,167, fill=b)
    canvas.create_polygon(51,87, 64,83, 124,104, 110,109, fill=b)
    canvas.create_polygon(99,122, 143,106, 143,137, 99,153, fill=t.SURFACE)
    for x, width in ((104,2),(109,1),(113,3),(119,1),(123,2),(128,1),(133,3),(138,1)):
        y = 124-(x-104)*.36
        canvas.create_line(x,y,x,y+19,fill=t.TEXT,width=width)
    canvas.create_polygon(148,57, 167,67, 129,110, 106,118, fill=beam, stipple="gray50")
    canvas.create_polygon(199,55, 221,47, 246,126, 237,143, 221,144, 204,87,
                          fill=d, outline="")
    canvas.create_polygon(201,58, 215,53, 238,124, 230,133, 221,129, fill=t.SURFACE)
    canvas.create_polygon(144,45, 177,17, 219,12, 238,29, 235,47, 194,77, 157,71,
                          fill=t.SURFACE, outline=c)
    canvas.create_polygon(144,45, 177,43, 193,55, 194,76, 157,71, 147,63, fill=d)
    canvas.create_polygon(151,52, 173,51, 183,57, 183,66, 158,64, fill=t.PRIMARY)
    canvas.create_line(156,59,180,61,fill=beam,width=4,capstyle="round")


class BarcodeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Barcode Product Management")
        self.geometry("1260x780")
        self.minsize(960, 600)
        self.configure(bg=t.BG)
        t.setup(self)
        init_db()
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.pending = None
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.toast_job = None
        self.sidebar = frame(self, t.SIDEBAR, width=224)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.main_area = frame(self, t.BG)
        self.main_area.pack(side="left", fill="both", expand=True)
        self.logo = None
        logo = cv2.imread(str(LOGO_PATH))
        if logo is not None:
            self.logo = photo_image(self, logo, 110, 110)
        self.build_sidebar()
        self.bind("<Control-f>", self.focus_search)
        self.show_home()

    def destroy(self):
        self.worker.shutdown(wait=False, cancel_futures=True)
        super().destroy()

    def build_sidebar(self):
        brand = frame(self.sidebar)
        brand.pack(fill="x", pady=(26, 28))
        icon(brand, "barcode", 42, color=t.WHITE).pack()
        label(brand, "BARCODE", "hero", t.WHITE).pack(pady=(6, 0))
        label(brand, "Product Management", "caption", t.WHITE).pack()
        self.nav = {}
        pages = (
            ("home", "Home", self.show_home), ("scan", "Scan Product", self.show_scan),
            ("add", "Add Product", self.show_add), ("edit", "Update Product", self.show_update),
            ("delete", "Delete Product", self.show_delete), ("list", "Product List", self.show_product_list),
        )
        for key, title, action in pages:
            button = Button(self.sidebar, title, action, "nav", key)
            button.pack(fill="x", padx=14, pady=3)
            self.nav[key] = button
        footer = frame(self.sidebar)
        footer.pack(side="bottom", fill="x", padx=22, pady=20)
        frame(footer, t.ILLUSTRATION[3], height=1).pack(fill="x", pady=(0, 12))
        label(footer, "Barcode System v1.0", "caption", t.WHITE).pack(anchor="w")

    def create_page(self, key, title, subtitle, scroll=False):
        if self.pending is not None:
            self.pending.cancel()
            self.pending = None
        for widget in self.main_area.winfo_children():
            widget.destroy()
        self.unbind("<MouseWheel>")
        self.unbind("<FocusIn>")
        self.page_key = key
        self.search_box = None
        for name, button in self.nav.items():
            button.active = name == key
            button.paint()
        self.heading = frame(self.main_area)
        self.heading.pack(fill="x", padx=24, pady=(20, 16))
        icon(self.heading, "dashboard" if key == "home" else key, 28, bg=t.TINT).pack(
            side="left", padx=(0, 12))
        titles = frame(self.heading)
        titles.pack(side="left")
        label(titles, title, "title").pack(anchor="w")
        label(titles, subtitle, "caption", t.MUTED).pack(anchor="w")
        if not scroll:
            page = frame(self.main_area)
            page.pack(fill="both", expand=True, padx=24, pady=(0, 20))
            return page

        viewport = frame(self.main_area)
        viewport.pack(fill="both", expand=True, padx=(24, 8), pady=(0, 12))
        canvas = tk.Canvas(viewport, bg=t.BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(viewport, style="App.Vertical.TScrollbar", command=canvas.yview)
        def update_scrollbar(first, last):
            scrollbar.set(first, last)
            if float(first) <= 0 and float(last) >= 1:
                scrollbar.place_forget()
            else:
                scrollbar.place(relx=1, relheight=1, anchor="ne")

        canvas.configure(yscrollcommand=update_scrollbar)
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 16))
        page = frame(canvas)
        window = canvas.create_window(0, 0, anchor="nw", window=page)
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        page.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))

        def scroll_wheel(event):
            if event.widget == canvas or str(event.widget).startswith(str(page) + "."):
                canvas.yview_scroll(-int(event.delta/120), "units")

        def reveal(event):
            widget = event.widget
            if str(widget).startswith(str(page) + "."):
                top = widget.winfo_rooty() - canvas.winfo_rooty()
                bottom = top + widget.winfo_height()
                shift = min(0, top) or max(0, bottom - canvas.winfo_height())
                if shift:
                    extent = page.winfo_height()
                    canvas.yview_moveto(max(0, canvas.yview()[0]+shift/extent))

        self.bind("<MouseWheel>", scroll_wheel)
        self.bind("<FocusIn>", reveal)
        return page

    def toast(self, text, color=t.SUCCESS):
        if self.toast_job:
            self.after_cancel(self.toast_job)
        previous = getattr(self, "toast_widget", None)
        if previous is not None and previous.winfo_exists():
            previous.destroy()
        panel = frame(self.main_area, t.TINT, highlightbackground=t.BORDER, highlightthickness=1)
        self.toast_widget = panel
        label(panel, text, "body", color, padx=16, pady=10).pack()

        def raise_toast(step=0):
            if not panel.winfo_exists():
                return
            panel.place(relx=1, rely=1, x=-24, y=-20 + 20*(1-step/8)**2, anchor="se")
            if step < 8:
                self.toast_job = self.after(24, raise_toast, step+1)
            else:
                self.toast_job = self.after(3600, dismiss)

        def dismiss():
            self.toast_job = None
            if panel.winfo_exists():
                panel.destroy()

        raise_toast()

    def focus_search(self, _=None):
        if self.search_box is None:
            self.show_product_list()
        self.search_box.focus_set()
        return "break"

    def search_field(self, parent, variable):
        group = frame(parent, t.TINT, padx=6)
        icon(group, "search", 16).pack(side="left", padx=(2, 6))
        label(group, "Search", "caption", t.MUTED).pack(side="left", padx=(0, 6))
        self.search_box = entry(group, variable, width=20)
        self.search_box.pack(side="left")
        return group

    def show_home(self):
        page = self.create_page("home", "Dashboard",
                                "Barcode Detection & Product Management System", scroll=True)
        query = tk.StringVar()
        self.search_field(self.heading, query).pack(side="right")
        self.search_box.bind("<Return>", lambda _: self.show_product_list(query.get()))
        self.search_box.bind("<Control-f>", lambda _: self.focus_search())
        hero = Card(page, t.HERO)
        hero.pack(fill="x", pady=(0, 14))
        art = tk.Canvas(hero.body, width=254, height=180, bg=t.HERO, highlightthickness=0)
        art.pack(side="right")
        draw_scanner(art)
        if self.logo:
            tk.Label(hero.body, image=self.logo, bg=t.HERO).pack(side="left", padx=(0, 16))
        copy = frame(hero.body)
        copy.pack(side="left", fill="x", expand=True)
        label(copy, "Barcode Detection System", "hero", wraplength=380).pack(anchor="w")
        label(copy, "Group 06", "button", t.PRIMARY).pack(anchor="w", pady=(2, 8))
        hero_description = label(copy, "Detect and decode barcodes from product images, then look up and manage product information.",
                            color=t.MUTED, wraplength=340)
        hero_description.pack(anchor="w", fill="x")
        actions = frame(copy)
        actions.pack(anchor="w", pady=(14, 0))
        Button(actions, "Scan Product", self.show_scan, symbol="scan").pack(side="left", padx=(0, 8))
        Button(actions, "Manage Products", self.show_product_list, "secondary", "list").pack(side="left")

        def resize_hero(event):
            compact = event.width < 825
            if compact and art.winfo_manager():
                art.pack_forget()
            elif not compact and not art.winfo_manager():
                art.pack(side="right", before=copy)
            hero_description.configure(wraplength=max(320, min(505, event.width-(160 if compact else 414))))

        hero.bind("<Configure>", resize_hero, add="+")
        try:
            products = get_all_products()
            categories = {p["category"].strip().casefold() for p in products
                          if p["category"] and p["category"].strip()}
            counts = str(len(products)), str(len(categories))
        except sqlite3.Error:
            counts = "—", "—"
            self.toast("Product statistics are unavailable.", t.DANGER)
        metrics = frame(page)
        metrics.pack(fill="x", pady=(0, 14))
        for i, (title, symbol, value) in enumerate((
            ("Total Products", "box", counts[0]), ("Categories", "tag", counts[1]),
            ("Add Product", "add", self.show_add), ("Update Product", "edit", self.show_update),
        )):
            metrics.columnconfigure(i, weight=1, uniform="metric")
            panel = Card(metrics, padding=12)
            panel.grid(row=0, column=i, sticky="nsew", padx=(0, 12 if i < 3 else 0))
            if callable(value):
                Button(panel.body, title, value, "secondary", symbol).pack(fill="x", pady=4)
            else:
                icon(panel.body, symbol, 26, bg=t.TINT).pack(side="left", padx=(0, 10))
                data = frame(panel.body)
                data.pack(side="left")
                label(data, title, "caption", t.MUTED).pack(anchor="w")
                label(data, value, "value").pack(anchor="w")
        details = frame(page)
        details.pack(fill="x", pady=(0, 4))
        details.columnconfigure(0, weight=3, uniform="details")
        details.columnconfigure(1, weight=2, uniform="details")
        overview = Card(details)
        overview.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        section(overview.body, "Project Overview", "book")
        inset = frame(overview.body, t.TINT, padx=14, pady=12)
        inset.pack(fill="both", expand=True)
        description = label(inset, "The system detects and decodes barcodes from product images and uses the decoded barcode to find product information in SQLite.\n\nYou can add, update, delete, and view products.",
                            color=t.MUTED, wraplength=335)
        description.pack(fill="x", anchor="n")
        inset.bind("<Configure>", lambda e: description.configure(wraplength=max(200, e.width-28)))
        members = Card(details)
        members.grid(row=0, column=1, sticky="nsew")
        section(members.body, "Group Members", "person")
        for name in MEMBERS:
            row = frame(members.body, t.TINT, padx=8, pady=3)
            row.pack(fill="x", pady=(0, 5))
            icon(row, "person", 16).pack(side="left", padx=(0, 8))
            label(row, name, "field").pack(side="left")

    def choose_image(self):
        return filedialog.askopenfilename(parent=self, title="Select barcode image",
                                          filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])

    def process_async(self, owner, path, callback):
        future = self.worker.submit(process_barcode_image, path)
        self.pending = future

        def poll():
            if future != self.pending or not owner.winfo_exists():
                return
            if not future.done():
                self.after(30, poll)
                return
            self.pending = None
            try:
                result = future.result()
            except Exception:
                result = None, None, None, "Could not process this image."
            callback(*result)

        self.after(30, poll)

    def show_scan(self):
        page = self.create_page("scan", "Scan Product",
                                "Decode a barcode from an image and look up the product")
        page.columnconfigure(0, weight=3, uniform="scan")
        page.columnconfigure(1, weight=2, uniform="scan")
        page.rowconfigure(0, weight=1)
        upload = Card(page)
        upload.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        section(upload.body, "Image Preview", "image")
        preview = frame(upload.body, t.TINT, width=32, height=32)
        preview.pack(fill="both", expand=True, pady=(0, 12))
        preview.pack_propagate(False)
        placeholder = frame(preview)
        placeholder.place(relx=.5, rely=.5, anchor="center")
        icon(placeholder, "barcode", 40).pack()
        label(placeholder, "No image selected", "body", t.MUTED).pack()
        picture = tk.Label(preview, bg=t.TINT)
        toolbar = frame(upload.body)
        toolbar.pack(fill="x")
        indicator = ttk.Progressbar(upload.body, mode="indeterminate", style="App.Horizontal.TProgressbar")
        info = Card(page)
        info.grid(row=0, column=1, sticky="nsew")
        section(info.body, "Product Information", "box")
        details = frame(info.body, t.WHITE, padx=12, pady=8)
        details.pack(fill="x")
        cells = {}
        for key, title in FIELDS:
            row = frame(details)
            row.pack(fill="x", pady=5)
            label(row, title, "caption", t.MUTED).pack(anchor="w")
            cell = label(row, "—", wraplength=240)
            cell.pack(fill="x")
            cells[key] = cell
        status = label(info.body, "Select an image to get started", "body", t.MUTED,
                       wraplength=260)
        status.pack(anchor="w", fill="x", pady=(14, 0))
        def wrap_details(event):
            status.configure(wraplength=max(130, event.width-40))
            for cell in cells.values():
                cell.configure(wraplength=max(100, event.width-64))

        info.body.bind("<Configure>", wrap_details, add="+")
        selected_path = None
        current_image = None

        def draw_preview(_=None):
            if current_image is None:
                return
            picture.photo = photo_image(picture, current_image, max(1, preview.winfo_width()-8),
                                        max(1, preview.winfo_height()-8))
            picture.configure(image=picture.photo)
            picture.place(relx=.5, rely=.5, anchor="center")

        preview.bind("<Configure>", draw_preview)

        def finished(barcode, barcode_type, image, error):
            nonlocal current_image
            indicator.stop()
            indicator.pack_forget()
            choose.set_enabled(True)
            scan.set_enabled(True)
            current_image = image
            if image is not None:
                placeholder.place_forget()
                draw_preview()
            if error:
                if image is None:
                    placeholder.winfo_children()[-1].configure(text="Image unavailable")
                status.configure(text=error, fg=t.DANGER)
                return
            cells["barcode"].configure(text=barcode)
            try:
                product = get_product_by_barcode(barcode)
            except sqlite3.Error:
                status.configure(text="Barcode decoded. Product lookup failed.", fg=t.DANGER)
                return
            if product is None:
                status.configure(text=f"{barcode_type} decoded · Product not found", fg=t.PRIMARY)
                return
            for key, cell in cells.items():
                value = price_text(product[key]) if key == "price" else product[key]
                cell.configure(text=value if value is not None and value != "" else "—")
            status.configure(text=f"Product found · {barcode_type} detected", fg=t.SUCCESS)

        def run_scan():
            nonlocal current_image
            if not selected_path:
                return
            current_image = None
            picture.place_forget()
            placeholder.place(relx=.5, rely=.5, anchor="center")
            placeholder.winfo_children()[-1].configure(text="Processing image…")
            for cell in cells.values():
                cell.configure(text="—")
            status.configure(text="Detecting barcode…", fg=t.PRIMARY)
            choose.set_enabled(False)
            scan.set_enabled(False)
            indicator.pack(fill="x", pady=(8, 0))
            indicator.start(15)
            self.process_async(page, selected_path, finished)

        def select():
            nonlocal selected_path
            path = self.choose_image()
            if path:
                selected_path = path
                run_scan()

        choose = Button(toolbar, "Choose Image", select, "secondary", "image")
        choose.pack(side="left", padx=(0, 8))
        scan = Button(toolbar, "Scan Again", run_scan, symbol="scan")
        scan.pack(side="left")
        scan.set_enabled(False)


    def show_add(self):
        self.show_product_form(False)

    def show_update(self, barcode=None):
        self.show_product_form(True, barcode)

    def show_product_form(self, editing, initial_barcode=None):
        title = "Update Product" if editing else "Add Product"
        subtitle = "Find a product by barcode and edit its details" if editing else "Register a product from its barcode"
        page = self.create_page("edit" if editing else "add", title, subtitle, scroll=True)
        card = Card(page)
        card.pack(fill="x", pady=(0, 8))
        section(card.body, "Product Details", "box")
        fields = {key: tk.StringVar() for key, _ in FIELDS}
        lookup = tk.StringVar(value=initial_barcode or "")
        loaded_barcode = None
        busy = False
        inputs = {}

        def feedback(text, color=t.MUTED):
            message.configure(text=text, fg=color)

        def set_editable():
            available = not busy and (not editing or loaded_barcode is not None)
            for widget in inputs.values():
                widget.configure(state="normal" if available else "disabled")
            ready = available and bool(fields["barcode"].get())
            save.set_enabled(ready)
            extract.set_enabled(not busy)
            if editing:
                find.set_enabled(not busy and bool(lookup.get().strip()))
                barcode_entry.configure(state="disabled" if busy else "normal")

        def reset_loaded(*_):
            nonlocal loaded_barcode
            loaded_barcode = None
            for variable in fields.values():
                variable.set("")
            feedback("Find a product to load its current details.")
            set_editable()

        def load_product(code):
            nonlocal loaded_barcode
            if not code:
                return
            try:
                product = get_product_by_barcode(code)
            except sqlite3.Error:
                feedback("Product lookup failed. Try again.", t.DANGER)
                return
            if product is None:
                feedback("No product matches this barcode.", t.DANGER)
                return
            loaded_barcode = product["barcode"]
            for key, variable in fields.items():
                value = product[key]
                variable.set("" if value is None else value)
            feedback("Product loaded. Edit the details below.", t.SUCCESS)
            set_editable()

        def extracted(barcode, _kind, _image, error):
            nonlocal busy
            busy = False
            progress.stop()
            progress.pack_forget()
            set_editable()
            if error:
                feedback(error, t.DANGER)
                return
            if editing:
                lookup.set(barcode)
                load_product(barcode)
                return
            try:
                duplicate = get_product_by_barcode(barcode)
            except sqlite3.Error:
                feedback("Could not verify this barcode in the database.", t.DANGER)
                return
            if duplicate:
                feedback("This barcode already belongs to a product.", t.DANGER)
                return
            fields["barcode"].set(barcode)
            feedback("Barcode decoded. Enter the product details.", t.SUCCESS)
            set_editable()
            inputs["name"].focus_set()

        def choose():
            nonlocal busy
            path = self.choose_image()
            if not path:
                return
            if editing:
                lookup.set("")
            else:
                fields["barcode"].set("")
            busy = True
            set_editable()
            feedback("Reading the barcode…", t.PRIMARY)
            progress.pack(fill="x", pady=(4, 0), before=details)
            progress.start(15)
            self.process_async(page, path, extracted)

        bar_label = "Barcode lookup" if editing else "Barcode"
        label(card.body, bar_label, "field").pack(anchor="w", pady=(0, 4))
        barcode_row = frame(card.body)
        barcode_row.pack(fill="x")
        barcode_entry = entry(barcode_row, lookup if editing else fields["barcode"],
                              state="normal" if editing else "readonly")
        barcode_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        if editing:
            find = Button(barcode_row, "Find Product", lambda: load_product(lookup.get().strip()),
                          "primary", "search")
            find.pack(side="left", padx=(0, 8))
            barcode_entry.bind("<Return>", lambda _: find.invoke())
        extract = Button(barcode_row, "Read from Image", choose, "secondary", "scan")
        extract.pack(side="left")
        initial = "Find a product to load its current details." if editing else "Choose a barcode image to fill this field."
        message = label(card.body, initial, "body", t.MUTED)
        message.pack(fill="x", pady=(10, 12))
        progress = ttk.Progressbar(card.body, mode="indeterminate", style="App.Horizontal.TProgressbar")
        details = frame(card.body)
        details.pack(fill="x")

        def clear_validation(_):
            if message.cget("fg") == t.DANGER:
                feedback("Review the product details before saving.")

        for column in range(3):
            details.columnconfigure(column, weight=1, uniform="field")
        for index, (key, caption) in enumerate(FIELDS[1:]):
            field = frame(details)
            if index == 0:
                field.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 12))
            else:
                field.grid(row=1, column=index-1, sticky="ew", padx=(0, 12 if index < 3 else 0))
            label(field, caption, "field").pack(anchor="w", pady=(0, 4))
            widget = entry(field, fields[key])
            widget.pack(fill="x", pady=(0, 10))
            widget.bind("<KeyRelease>", clear_validation)
            inputs[key] = widget

        def submit():
            barcode, name, category, price, expiry = [v.get().strip() for v in fields.values()]
            if not barcode or (editing and loaded_barcode != barcode):
                return
            if not editing:
                for key, value, caption in (
                    ("name", name, "a product name"), ("category", category, "a category"),
                    ("price", price, "a price"), ("expiry_date", expiry, "an expiry date"),
                ):
                    if not value:
                        feedback(f"Enter {caption}.", t.DANGER)
                        inputs[key].focus_set()
                        return
            try:
                price = int(price)
                if not -(2**63) <= price < 2**63:
                    raise ValueError
            except ValueError:
                feedback("Enter a whole number within the supported price range.", t.DANGER)
                inputs["price"].focus_set()
                return
            operation = update_product if editing else add_product
            try:
                success = operation(barcode, name, category, price, expiry)
            except sqlite3.Error:
                feedback("The product could not be saved. Try again.", t.DANGER)
                return
            if success:
                self.show_product_list()
                self.toast("Product updated." if editing else "Product added.")
            else:
                error = "This product no longer exists." if editing else "This barcode already belongs to a product."
                feedback(error, t.DANGER)

        actions = frame(card.body)
        actions.pack(fill="x", pady=(8, 0))
        save = Button(actions, "Save Changes" if editing else "Add Product",
                      submit, symbol="edit" if editing else "add")
        save.pack(side="right")
        Button(actions, "Cancel", self.show_product_list, "secondary").pack(side="right", padx=(0, 8))
        if editing:
            lookup.trace_add("write", reset_loaded)
            if initial_barcode:
                load_product(initial_barcode)
        set_editable()

    def show_delete(self, barcode=None):
        self.show_table(True, selected_barcode=barcode)

    def show_product_list(self, query=""):
        self.show_table(False, query=query)

    def show_table(self, deleting, query="", selected_barcode=None):
        key = "delete" if deleting else "list"
        title = "Delete Product" if deleting else "Product List"
        subtitle = "Select a product to review before deleting it" if deleting else "Browse products stored in the database"
        page = self.create_page(key, title, subtitle)
        search = tk.StringVar(value=query)
        self.search_field(self.heading, search).pack(side="right")
        panel = Card(page)
        panel.pack(fill="both", expand=True)
        table = ProductTable(panel.body)
        table.pack(fill="both", expand=True, pady=(0, 12))
        footer = frame(panel.body)
        footer.pack(fill="x")
        summary = label(footer, "", "caption", t.MUTED, wraplength=310)
        summary.pack(side="left", fill="x", expand=True)
        products = []

        def selection(_=None):
            product = table.selected()
            if deleting:
                action.set_enabled(product is not None)
            else:
                edit.set_enabled(product is not None)
                remove.set_enabled(product is not None)
            if deleting and product is not None:
                summary.configure(text=f'{product["name"]}  ·  {product["barcode"]}')

        def filter_rows(*_):
            term = search.get().strip().casefold()
            visible = [p for p in products if any(term in str(p[key] or "").casefold()
                                                   for key in ("barcode", "name", "category"))]
            table.load(visible)
            if visible:
                text = f"{len(visible)} of {len(products)} products" if term else f"{len(products)} products"
                if deleting:
                    text += " · Select a row to delete"
            else:
                text = "No matching products" if term else "0 products"
            table.empty.configure(text="No matching products" if term else "No products to display")
            summary.configure(text=text)
            selection()

        def refresh():
            nonlocal products
            try:
                products = get_all_products()
            except sqlite3.Error:
                products = []
                filter_rows()
                table.empty.configure(text="Could not load products")
                self.toast("Product list is unavailable.", t.DANGER)
                return
            filter_rows()

        def remove_product():
            product = table.selected()
            if product is None or not confirm_delete(self, product):
                return
            try:
                deleted = delete_product(product["barcode"])
            except sqlite3.Error:
                self.toast("Could not delete the product.", t.DANGER)
                return
            refresh()
            self.toast("Product deleted." if deleted else "The product no longer exists.",
                       t.SUCCESS if deleted else t.DANGER)

        if deleting:
            action = Button(footer, "Delete Selected Product", remove_product, "danger", "delete")
            action.pack(side="right")
        else:
            remove = Button(footer, "Delete", lambda: self.show_delete(table.selected()["barcode"]),
                            "secondary", "delete")
            remove.pack(side="right")
            edit = Button(footer, "Edit Product", lambda: self.show_update(table.selected()["barcode"]),
                          "secondary", "edit")
            edit.pack(side="right", padx=(0, 8))
        table.tree.bind("<<TreeviewSelect>>", selection)
        search.trace_add("write", filter_rows)
        refresh()
        if selected_barcode is not None:
            for item, product in table.rows.items():
                if product["barcode"] == selected_barcode:
                    table.tree.selection_set(item)
                    table.tree.focus(item)
                    table.tree.see(item)
                    selection()
                    break


if __name__ == "__main__":
    if sys.platform == "win32":
        # Use Windows system DPI for Tk point fonts and keep native text crisp.
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    BarcodeApp().mainloop()
