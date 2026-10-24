import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

import cv2
import numpy as np
import base64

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
# COLORS
# =========================================================

BG = "#F3F6FA"

SIDEBAR = "#172B4D"
SIDEBAR_HOVER = "#223B66"

PRIMARY = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"

WHITE = "#FFFFFF"

TEXT = "#1F2937"
MUTED = "#6B7280"

DANGER = "#DC2626"

BORDER = "#D9E0E8"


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


# =========================================================
# GUI APPLICATION
# =========================================================

class BarcodeApp(tk.Tk):

    # =====================================================
    # INITIALIZE
    # =====================================================

    def __init__(self):

        super().__init__()

        self.title(
            "Barcode Product Management"
        )

        self.geometry(
            "1200x760"
        )

        self.minsize(
            1050,
            650
        )

        self.configure(
            bg=BG
        )

        # Database
        init_db()

        # Giữ reference ảnh Tkinter
        self.current_photo = None

        # Style
        self.setup_styles()

        # =================================================
        # SIDEBAR
        # =================================================

        self.sidebar = tk.Frame(
            self,
            bg=SIDEBAR,
            width=230
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(
            False
        )

        # =================================================
        # MAIN AREA
        # =================================================

        self.main_area = tk.Frame(
            self,
            bg=BG
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.build_sidebar()

        self.show_home()


    # =====================================================
    # STYLE
    # =====================================================

    def setup_styles(self):

        style = ttk.Style()

        style.theme_use(
            "clam"
        )

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            rowheight=32,
            fieldbackground=WHITE,
            borderwidth=0,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E8EEF7",
            foreground=TEXT,
            font=("Arial", 10, "bold"),
            relief="flat"
        )

        style.map(
            "Treeview",
            background=[
                (
                    "selected",
                    "#DBEAFE"
                )
            ],
            foreground=[
                (
                    "selected",
                    TEXT
                )
            ]
        )


    # =====================================================
    # SIDEBAR
    # =====================================================

    def build_sidebar(self):

        # Logo text
        logo_frame = tk.Frame(
            self.sidebar,
            bg=SIDEBAR
        )

        logo_frame.pack(
            fill="x",
            pady=(30, 35)
        )

        tk.Label(
            logo_frame,
            text="BARCODE",
            bg=SIDEBAR,
            fg=WHITE,
            font=("Arial", 20, "bold")
        ).pack()

        tk.Label(
            logo_frame,
            text="Product Management",
            bg=SIDEBAR,
            fg="#CBD5E1",
            font=("Arial", 10)
        ).pack(
            pady=(4, 0)
        )

        # Menu
        self.create_sidebar_button(
            "Home",
            self.show_home
        )

        self.create_sidebar_button(
            "Scan Product",
            self.show_scan
        )

        self.create_sidebar_button(
            "Add Product",
            self.show_add
        )

        self.create_sidebar_button(
            "Update Product",
            self.show_update
        )

        self.create_sidebar_button(
            "Delete Product",
            self.show_delete
        )

        self.create_sidebar_button(
            "Product List",
            self.show_product_list
        )

        # Khoảng trống
        tk.Frame(
            self.sidebar,
            bg=SIDEBAR
        ).pack(
            fill="both",
            expand=True
        )

        # Footer
        tk.Label(
            self.sidebar,
            text="Barcode System v1.0",
            bg=SIDEBAR,
            fg="#94A3B8",
            font=("Arial", 9)
        ).pack(
            pady=20
        )


    # =====================================================
    # SIDEBAR BUTTON
    # =====================================================

    def create_sidebar_button(
        self,
        text,
        command
    ):

        button = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=SIDEBAR_HOVER,
            activeforeground=WHITE,
            relief="flat",
            borderwidth=0,
            anchor="w",
            padx=30,
            pady=14,
            font=("Arial", 11),
            cursor="hand2"
        )

        button.pack(
            fill="x"
        )

        # Hover
        button.bind(
            "<Enter>",
            lambda e:
            button.config(
                bg=SIDEBAR_HOVER
            )
        )

        button.bind(
            "<Leave>",
            lambda e:
            button.config(
                bg=SIDEBAR
            )
        )


    # =====================================================
    # CLEAR MAIN AREA
    # =====================================================

    def clear_main(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

        self.current_photo = None


    # =====================================================
    # CREATE PAGE
    # =====================================================

    def create_page(
        self,
        title,
        subtitle=""
    ):

        self.clear_main()

        wrapper = tk.Frame(
            self.main_area,
            bg=BG,
            padx=35,
            pady=30
        )

        wrapper.pack(
            fill="both",
            expand=True
        )

        # Page title
        tk.Label(
            wrapper,
            text=title,
            bg=BG,
            fg=TEXT,
            font=("Arial", 24, "bold")
        ).pack(
            anchor="w"
        )

        # Subtitle
        if subtitle:

            tk.Label(
                wrapper,
                text=subtitle,
                bg=BG,
                fg=MUTED,
                font=("Arial", 11)
            ).pack(
                anchor="w",
                pady=(5, 20)
            )

        return wrapper


    # =====================================================
    # CREATE CARD
    # =====================================================

    def create_card(
        self,
        parent
    ):

        card = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=25,
            pady=25
        )

        card.pack(
            fill="both",
            expand=True,
            pady=15
        )

        return card


    # =====================================================
    # PRIMARY BUTTON
    # =====================================================

    def create_primary_button(
        self,
        parent,
        text,
        command,
        danger=False
    ):

        if danger:

            bg = DANGER
            active = "#B91C1C"

        else:

            bg = PRIMARY
            active = PRIMARY_HOVER

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=WHITE,
            activebackground=active,
            activeforeground=WHITE,
            relief="flat",
            borderwidth=0,
            padx=22,
            pady=11,
            font=("Arial", 10, "bold"),
            cursor="hand2"
        )


    # =====================================================
    # FORM ROW
    # =====================================================

    def create_form_row(
        self,
        parent,
        label_text,
        variable,
        row,
        readonly=False
    ):

        tk.Label(
            parent,
            text=label_text,
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 10, "bold"),
            anchor="w"
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=(0, 20),
            pady=10
        )

        entry = tk.Entry(
            parent,
            textvariable=variable,
            width=38,
            font=("Arial", 11),
            relief="solid",
            borderwidth=1
        )

        if readonly:

            entry.configure(
                state="readonly",
                readonlybackground="#F8FAFC"
            )

        entry.grid(
            row=row,
            column=1,
            pady=10,
            ipady=7
        )


    # =====================================================
    # SHOW OPENCV IMAGE
    # =====================================================

    def show_cv_image(
        self,
        image,
        parent,
        max_width=420,
        max_height=420
    ):

        if image is None:
            return

        h, w = image.shape[:2]

        scale = min(
            max_width / w,
            max_height / h,
            1
        )

        new_width = int(
            w * scale
        )

        new_height = int(
            h * scale
        )

        resized = cv2.resize(
            image,
            (
                new_width,
                new_height
            )
        )

        success, encoded = cv2.imencode(
            ".png",
            resized
        )

        if not success:
            return

        image_data = base64.b64encode(
            encoded.tobytes()
        )

        photo = tk.PhotoImage(
            data=image_data
        )

        self.current_photo = photo

        tk.Label(
            parent,
            image=photo,
            bg="#F8FAFC"
        ).pack(
            pady=10
        )


    # =====================================================
    # HOME PAGE
    # =====================================================

    def show_home(self):

        page = self.create_page(
            "Dashboard",
            "Barcode Detection & Product Management System"
        )

        card = self.create_card(
            page
        )

        # =================================================
        # LOGO HCMUT
        # =================================================

        logo = cv2.imread(
            str(LOGO_PATH)
        )

        if logo is not None:

            self.show_cv_image(
                logo,
                card,
                max_width=120,
                max_height=120
            )

        # =================================================
        # PROJECT TITLE
        # =================================================

        tk.Label(
            card,
            text="BARCODE DETECTION SYSTEM",
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 20, "bold")
        ).pack(
            pady=(3, 3)
        )

        tk.Label(
            card,
            text="GROUP 06",
            bg=WHITE,
            fg=PRIMARY,
            font=("Arial", 12, "bold")
        ).pack(
            pady=(0, 15)
        )

        # =================================================
        # PROJECT DESCRIPTION
        # =================================================

        description_frame = tk.Frame(
            card,
            bg="#F8FAFC",
            padx=25,
            pady=15
        )

        description_frame.pack(
            fill="x",
            padx=60,
            pady=(0, 15)
        )

        tk.Label(
            description_frame,
            text="PROJECT OVERVIEW",
            bg="#F8FAFC",
            fg=MUTED,
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            pady=(0, 8)
        )

        description = (
            "The system detects and decodes barcodes from product images, "
            "then uses the decoded barcode to search for product information "
            "stored in an SQLite database.\n\n"
            "The application also supports adding, updating, deleting, "
            "and viewing product information."
        )

        tk.Label(
            description_frame,
            text=description,
            bg="#F8FAFC",
            fg=TEXT,
            font=("Arial", 10),
            justify="left",
            wraplength=720
        ).pack(
            anchor="w"
        )

        # =================================================
        # GROUP MEMBERS
        # =================================================

        member_frame = tk.Frame(
            card,
            bg=WHITE
        )

        member_frame.pack(
            pady=(5, 5)
        )

        tk.Label(
            member_frame,
            text="GROUP MEMBERS",
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 12, "bold")
        ).pack(
            pady=(0, 8)
        )

        members = [
            "Nguyễn Quang Vinh",
            "Huỳnh Tấn Hòa",
            "Bùi Tấn Hợp",
            "Đoàn Thành Đạt"
        ]

        for index, member in enumerate(
            members,
            start=1
        ):

            tk.Label(
                member_frame,
                text=f"{index}. {member}",
                bg=WHITE,
                fg=TEXT,
                font=("Arial", 10),
                anchor="w"
            ).pack(
                anchor="w",
                pady=2
            )


    # =====================================================
    # SCAN PRODUCT
    # =====================================================

    def show_scan(self):

        page = self.create_page(
            "Scan Product",
            "Select a barcode image to identify a product."
        )

        card = self.create_card(
            page
        )

        # =================================================
        # BUTTON FRAME
        # =================================================

        button_frame = tk.Frame(
            card,
            bg=WHITE
        )

        button_frame.pack(
            fill="x",
            pady=(0, 20)
        )

        # =================================================
        # RESULT AREA
        # =================================================

        result_frame = tk.Frame(
            card,
            bg=WHITE
        )

        result_frame.pack(
            fill="both",
            expand=True
        )

        result_frame.grid_columnconfigure(
            0,
            weight=1
        )

        result_frame.grid_columnconfigure(
            1,
            weight=1
        )

        result_frame.grid_rowconfigure(
            0,
            weight=1
        )

        # =================================================
        # LEFT - IMAGE
        # =================================================

        image_frame = tk.Frame(
            result_frame,
            bg="#F8FAFC",
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=15,
            pady=15
        )

        image_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 15)
        )

        # =================================================
        # RIGHT - PRODUCT INFORMATION
        # =================================================

        info_frame = tk.Frame(
            result_frame,
            bg="#F8FAFC",
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=30,
            pady=30
        )

        info_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(15, 0)
        )

        # =================================================
        # SELECT IMAGE
        # =================================================

        def select_image():

            # Clear old content
            for widget in image_frame.winfo_children():
                widget.destroy()

            for widget in info_frame.winfo_children():
                widget.destroy()

            image_path = filedialog.askopenfilename(
                title="Select barcode image",
                filetypes=[
                    (
                        "Image files",
                        "*.png *.jpg *.jpeg *.bmp"
                    )
                ]
            )

            if not image_path:
                return

            (
                barcode,
                barcode_type,
                image,
                error
            ) = process_barcode_image(
                image_path
            )

            self.show_cv_image(
                image,
                image_frame,
                max_width=420,
                max_height=420
            )

            if error:

                messagebox.showerror(
                    "Scan Error",
                    error
                )

                return

            # =================================================
            # BARCODE INFORMATION
            # =================================================

            tk.Label(
                info_frame,
                text="BARCODE INFORMATION",
                bg="#F8FAFC",
                fg=MUTED,
                font=("Arial", 10, "bold")
            ).pack(
                anchor="w"
            )

            tk.Label(
                info_frame,
                text=barcode,
                bg="#F8FAFC",
                fg=PRIMARY,
                font=("Arial", 18, "bold")
            ).pack(
                anchor="w",
                pady=(8, 3)
            )

            tk.Label(
                info_frame,
                text=f"Type: {barcode_type}",
                bg="#F8FAFC",
                fg=MUTED,
                font=("Arial", 10)
            ).pack(
                anchor="w",
                pady=(0, 25)
            )

            # =================================================
            # DATABASE LOOKUP
            # =================================================

            product = get_product_by_barcode(
                barcode
            )

            if product is None:

                tk.Label(
                    info_frame,
                    text="PRODUCT NOT FOUND",
                    bg="#F8FAFC",
                    fg=DANGER,
                    font=("Arial", 17, "bold")
                ).pack(
                    anchor="w",
                    pady=20
                )

                return

            # =================================================
            # PRODUCT INFORMATION
            # =================================================

            tk.Label(
                info_frame,
                text="PRODUCT INFORMATION",
                bg="#F8FAFC",
                fg=MUTED,
                font=("Arial", 10, "bold")
            ).pack(
                anchor="w",
                pady=(0, 15)
            )

            product_info = [
                (
                    "Product name",
                    product["name"]
                ),
                (
                    "Category",
                    product["category"]
                ),
                (
                    "Price",
                    f"{product['price']:,} VND"
                ),
                (
                    "Expiry date",
                    product["expiry_date"]
                )
            ]

            for label_text, value in product_info:

                row = tk.Frame(
                    info_frame,
                    bg="#F8FAFC"
                )

                row.pack(
                    fill="x",
                    pady=7
                )

                tk.Label(
                    row,
                    text=f"{label_text}:",
                    bg="#F8FAFC",
                    fg=MUTED,
                    width=14,
                    anchor="w",
                    font=("Arial", 10)
                ).pack(
                    side="left"
                )

                tk.Label(
                    row,
                    text=value,
                    bg="#F8FAFC",
                    fg=TEXT,
                    anchor="w",
                    font=("Arial", 11, "bold")
                ).pack(
                    side="left"
                )

        self.create_primary_button(
            button_frame,
            "Select Barcode Image",
            select_image
        ).pack(
            anchor="w"
        )


    # =====================================================
    # ADD PRODUCT
    # =====================================================

    def show_add(self):

        page = self.create_page(
            "Add Product",
            (
                "Scan the barcode first, then "
                "enter the product information."
            )
        )

        card = self.create_card(
            page
        )

        barcode_var = tk.StringVar()
        name_var = tk.StringVar()
        category_var = tk.StringVar()
        price_var = tk.StringVar()
        expiry_var = tk.StringVar()

        # =================================================
        # SELECT BARCODE IMAGE
        # =================================================

        def select_image():

            image_path = filedialog.askopenfilename(
                title="Select barcode image",
                filetypes=[
                    (
                        "Image files",
                        "*.png *.jpg *.jpeg *.bmp"
                    )
                ]
            )

            if not image_path:
                return

            (
                barcode,
                _,
                _,
                error
            ) = process_barcode_image(
                image_path
            )

            if error:

                messagebox.showerror(
                    "Barcode Error",
                    error
                )

                return

            existing = get_product_by_barcode(
                barcode
            )

            if existing is not None:

                messagebox.showwarning(
                    "Product Exists",
                    (
                        "This barcode already exists "
                        "in the database."
                    )
                )

                return

            barcode_var.set(
                barcode
            )

            messagebox.showinfo(
                "Barcode Detected",
                f"Barcode: {barcode}"
            )

        self.create_primary_button(
            card,
            "Scan Barcode Image",
            select_image
        ).pack(
            pady=(0, 20)
        )

        # =================================================
        # FORM
        # =================================================

        form = tk.Frame(
            card,
            bg=WHITE
        )

        form.pack()

        self.create_form_row(
            form,
            "Barcode",
            barcode_var,
            0,
            True
        )

        self.create_form_row(
            form,
            "Name",
            name_var,
            1
        )

        self.create_form_row(
            form,
            "Category",
            category_var,
            2
        )

        self.create_form_row(
            form,
            "Price",
            price_var,
            3
        )

        self.create_form_row(
            form,
            "Expiry date",
            expiry_var,
            4
        )

        # =================================================
        # ADD PRODUCT
        # =================================================

        def confirm_add():

            barcode = barcode_var.get().strip()
            name = name_var.get().strip()
            category = category_var.get().strip()
            price_text = price_var.get().strip()
            expiry = expiry_var.get().strip()

            if not barcode:

                messagebox.showwarning(
                    "Missing Barcode",
                    "Please scan a barcode first."
                )

                return

            if (
                not name
                or not category
                or not price_text
                or not expiry
            ):

                messagebox.showwarning(
                    "Missing Information",
                    "Please fill in all fields."
                )

                return

            try:

                price = int(
                    price_text
                )

            except ValueError:

                messagebox.showerror(
                    "Invalid Price",
                    "Price must be a number."
                )

                return

            success = add_product(
                barcode,
                name,
                category,
                price,
                expiry
            )

            if success:

                messagebox.showinfo(
                    "Success",
                    "Product added successfully."
                )

                self.show_product_list()

            else:

                messagebox.showerror(
                    "Error",
                    "Product could not be added."
                )

        self.create_primary_button(
            card,
            "Confirm Add",
            confirm_add
        ).pack(
            pady=25
        )


    # =====================================================
    # UPDATE PRODUCT
    # =====================================================

    def show_update(self):

        page = self.create_page(
            "Update Product",
            (
                "Scan an existing product barcode "
                "and edit its information."
            )
        )

        card = self.create_card(
            page
        )

        barcode_var = tk.StringVar()
        name_var = tk.StringVar()
        category_var = tk.StringVar()
        price_var = tk.StringVar()
        expiry_var = tk.StringVar()

        # =================================================
        # SELECT BARCODE
        # =================================================

        def select_image():

            image_path = filedialog.askopenfilename(
                title="Select barcode image",
                filetypes=[
                    (
                        "Image files",
                        "*.png *.jpg *.jpeg *.bmp"
                    )
                ]
            )

            if not image_path:
                return

            (
                barcode,
                _,
                _,
                error
            ) = process_barcode_image(
                image_path
            )

            if error:

                messagebox.showerror(
                    "Barcode Error",
                    error
                )

                return

            product = get_product_by_barcode(
                barcode
            )

            if product is None:

                messagebox.showerror(
                    "Not Found",
                    "Product does not exist."
                )

                return

            barcode_var.set(
                product["barcode"]
            )

            name_var.set(
                product["name"]
            )

            category_var.set(
                product["category"]
            )

            price_var.set(
                product["price"]
            )

            expiry_var.set(
                product["expiry_date"]
            )

        self.create_primary_button(
            card,
            "Scan Product Barcode",
            select_image
        ).pack(
            pady=(0, 20)
        )

        # =================================================
        # FORM
        # =================================================

        form = tk.Frame(
            card,
            bg=WHITE
        )

        form.pack()

        self.create_form_row(
            form,
            "Barcode",
            barcode_var,
            0,
            True
        )

        self.create_form_row(
            form,
            "Name",
            name_var,
            1
        )

        self.create_form_row(
            form,
            "Category",
            category_var,
            2
        )

        self.create_form_row(
            form,
            "Price",
            price_var,
            3
        )

        self.create_form_row(
            form,
            "Expiry date",
            expiry_var,
            4
        )

        # =================================================
        # UPDATE PRODUCT
        # =================================================

        def confirm_update():

            barcode = barcode_var.get().strip()

            if not barcode:

                messagebox.showwarning(
                    "Missing Product",
                    "Please scan a product first."
                )

                return

            try:

                price = int(
                    price_var.get()
                )

            except ValueError:

                messagebox.showerror(
                    "Invalid Price",
                    "Price must be a number."
                )

                return

            success = update_product(
                barcode,
                name_var.get().strip(),
                category_var.get().strip(),
                price,
                expiry_var.get().strip()
            )

            if success:

                messagebox.showinfo(
                    "Success",
                    "Product updated successfully."
                )

                self.show_product_list()

            else:

                messagebox.showerror(
                    "Error",
                    "Product update failed."
                )

        self.create_primary_button(
            card,
            "Confirm Update",
            confirm_update
        ).pack(
            pady=25
        )


    # =====================================================
    # DELETE PRODUCT
    # =====================================================

    def show_delete(self):

        page = self.create_page(
            "Delete Product",
            (
                "Select a product from the list "
                "and delete it."
            )
        )

        card = self.create_card(
            page
        )

        tree = self.create_product_table(
            card
        )

        def refresh():

            self.load_products_to_tree(
                tree
            )

        refresh()

        def confirm_delete():

            selected = tree.selection()

            if not selected:

                messagebox.showwarning(
                    "No Selection",
                    "Please select a product first."
                )

                return

            values = tree.item(
                selected[0]
            )["values"]

            barcode = str(
                values[0]
            )

            name = str(
                values[1]
            )

            answer = messagebox.askyesno(
                "Confirm Delete",
                (
                    "Delete this product?\n\n"
                    f"{name}\n"
                    f"{barcode}"
                )
            )

            if not answer:
                return

            success = delete_product(
                barcode
            )

            if success:

                messagebox.showinfo(
                    "Success",
                    "Product deleted successfully."
                )

                refresh()

            else:

                messagebox.showerror(
                    "Error",
                    "Delete failed."
                )

        self.create_primary_button(
            card,
            "Delete Selected Product",
            confirm_delete,
            danger=True
        ).pack(
            pady=20
        )


    # =====================================================
    # PRODUCT LIST
    # =====================================================

    def show_product_list(self):

        page = self.create_page(
            "Product List",
            (
                "All products currently stored "
                "in the database."
            )
        )

        card = self.create_card(
            page
        )

        tree = self.create_product_table(
            card
        )

        self.load_products_to_tree(
            tree
        )


    # =====================================================
    # CREATE PRODUCT TABLE
    # =====================================================

    def create_product_table(
        self,
        parent
    ):

        table_frame = tk.Frame(
            parent,
            bg=WHITE
        )

        table_frame.pack(
            fill="both",
            expand=True
        )

        columns = (
            "barcode",
            "name",
            "category",
            "price",
            "expiry"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        tree.heading(
            "barcode",
            text="Barcode"
        )

        tree.heading(
            "name",
            text="Product Name"
        )

        tree.heading(
            "category",
            text="Category"
        )

        tree.heading(
            "price",
            text="Price"
        )

        tree.heading(
            "expiry",
            text="Expiry Date"
        )

        tree.column(
            "barcode",
            width=150,
            anchor="center"
        )

        tree.column(
            "name",
            width=260
        )

        tree.column(
            "category",
            width=160,
            anchor="center"
        )

        tree.column(
            "price",
            width=110,
            anchor="center"
        )

        tree.column(
            "expiry",
            width=130,
            anchor="center"
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(
            yscrollcommand=scrollbar.set
        )

        tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        return tree


    # =====================================================
    # LOAD PRODUCTS INTO TABLE
    # =====================================================

    def load_products_to_tree(
        self,
        tree
    ):

        # Clear current data
        for item in tree.get_children():

            tree.delete(
                item
            )

        products = get_all_products()

        for product in products:

            tree.insert(
                "",
                "end",
                values=(
                    product["barcode"],
                    product["name"],
                    product["category"],
                    f"{product['price']:,}",
                    product["expiry_date"]
                )
            )


# =========================================================
# PROGRAM ENTRY
# =========================================================

if __name__ == "__main__":

    app = BarcodeApp()

    app.mainloop()