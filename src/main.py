import tkinter as tk
from tkinter import ttk, filedialog, messagebox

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
# XỬ LÝ ẢNH BARCODE
# =========================================================

def process_barcode_image(image_path):
    """
    Đọc ảnh
    -> detect barcode
    -> decode barcode
    -> vẽ bounding box

    Return:
        barcode_data
        barcode_type
        result_image
        error_message
    """

    image = cv2.imread(image_path)

    if image is None:
        return None, None, None, "Cannot open image."

    # Detect barcode
    box, _ = detect_barcode(image)

    if box is None:
        return (
            None,
            None,
            image,
            "Barcode was not detected."
        )

    # Decode barcode
    data, barcode_type, _ = decode_barcode(
        image,
        box
    )

    # Vẽ bounding box
    draw_box = box.astype(np.int32)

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

    # Ghi barcode lên ảnh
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

    return data, barcode_type, image, None


# =========================================================
# GUI APPLICATION
# =========================================================

class BarcodeApp(tk.Tk):

    def __init__(self):

        super().__init__()

        self.title(
            "Barcode Product Management"
        )

        self.geometry(
            "1050x720"
        )

        self.minsize(
            900,
            600
        )

        # Giữ reference ảnh Tkinter
        self.current_photo = None

        # Khởi tạo database
        init_db()

        # Frame chính
        self.content = tk.Frame(
            self,
            padx=25,
            pady=25
        )

        self.content.pack(
            fill="both",
            expand=True
        )

        # Màn hình đầu
        self.show_home()


    # =====================================================
    # XÓA NỘI DUNG FRAME HIỆN TẠI
    # =====================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        self.current_photo = None


    # =====================================================
    # TITLE
    # =====================================================

    def create_title(self, text):

        title = tk.Label(
            self.content,
            text=text,
            font=("Arial", 22, "bold")
        )

        title.pack(
            pady=(0, 25)
        )


    # =====================================================
    # BACK BUTTON
    # =====================================================

    def create_back_button(self):

        tk.Button(
            self.content,
            text="← Back",
            width=12,
            command=self.show_home
        ).pack(
            anchor="w",
            pady=(0, 15)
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

        label = tk.Label(
            parent,
            text=label_text,
            width=15,
            anchor="w",
            font=("Arial", 11)
        )

        label.grid(
            row=row,
            column=0,
            padx=10,
            pady=8
        )

        entry = tk.Entry(
            parent,
            textvariable=variable,
            width=35,
            font=("Arial", 11)
        )

        if readonly:
            entry.config(
                state="readonly"
            )

        entry.grid(
            row=row,
            column=1,
            padx=10,
            pady=8
        )


    # =====================================================
    # HIỂN THỊ ẢNH OPENCV TRONG TKINTER
    # =====================================================

    def show_cv_image(
        self,
        image,
        parent,
        max_width=500,
        max_height=350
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
            (new_width, new_height)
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
            image=photo
        ).pack(
            pady=15
        )


    # =====================================================
    # HOME SCREEN
    # =====================================================

    def show_home(self):

        self.clear_content()

        self.create_title(
            "BARCODE PRODUCT MANAGEMENT"
        )

        tk.Label(
            self.content,
            text="Choose a function",
            font=("Arial", 13)
        ).pack(
            pady=(0, 25)
        )

        button_frame = tk.Frame(
            self.content
        )

        button_frame.pack()

        buttons = [
            (
                "Scan Product",
                self.show_scan
            ),
            (
                "Add Product",
                self.show_add
            ),
            (
                "Update Product",
                self.show_update
            ),
            (
                "Delete Product",
                self.show_delete
            ),
            (
                "Product List",
                self.show_product_list
            )
        ]

        for text, command in buttons:

            tk.Button(
                button_frame,
                text=text,
                width=30,
                height=2,
                font=("Arial", 12),
                command=command
            ).pack(
                pady=8
            )


    # =====================================================
    # SCAN PRODUCT
    # =====================================================

    def show_scan(self):

        self.clear_content()
        self.create_back_button()

        self.create_title(
            "SCAN PRODUCT"
        )

        result_frame = tk.Frame(
            self.content
        )

        result_frame.pack(
            fill="both",
            expand=True
        )

        def select_image():

            # Xóa kết quả cũ
            for widget in result_frame.winfo_children():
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
                result_frame
            )

            if error:

                messagebox.showerror(
                    "Scan Error",
                    error
                )

                return

            # Hiện barcode
            tk.Label(
                result_frame,
                text=(
                    f"Type: {barcode_type}\n"
                    f"Barcode: {barcode}"
                ),
                font=("Arial", 12, "bold")
            ).pack(
                pady=10
            )

            # Tra database
            product = get_product_by_barcode(
                barcode
            )

            if product is None:

                tk.Label(
                    result_frame,
                    text="PRODUCT NOT FOUND",
                    font=("Arial", 16, "bold")
                ).pack(
                    pady=10
                )

                return

            info = (
                f"Name: {product['name']}\n"
                f"Category: {product['category']}\n"
                f"Price: {product['price']} VND\n"
                f"Expiry date: {product['expiry_date']}"
            )

            tk.Label(
                result_frame,
                text=info,
                font=("Arial", 13),
                justify="left"
            ).pack(
                pady=10
            )

        tk.Button(
            self.content,
            text="Select Barcode Image",
            width=25,
            height=2,
            command=select_image
        ).pack(
            pady=10
        )


    # =====================================================
    # ADD PRODUCT
    # =====================================================

    def show_add(self):

        self.clear_content()
        self.create_back_button()

        self.create_title(
            "ADD PRODUCT"
        )

        barcode_var = tk.StringVar()
        name_var = tk.StringVar()
        category_var = tk.StringVar()
        price_var = tk.StringVar()
        expiry_var = tk.StringVar()

        # -------------------------------------------------
        # CHỌN ẢNH BARCODE
        # -------------------------------------------------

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

            barcode, _, _, error = \
                process_barcode_image(
                    image_path
                )

            if error:

                messagebox.showerror(
                    "Barcode Error",
                    error
                )

                return

            # Kiểm tra barcode đã tồn tại chưa
            existing_product = \
                get_product_by_barcode(
                    barcode
                )

            if existing_product is not None:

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


        tk.Button(
            self.content,
            text="Select Barcode Image",
            width=25,
            command=select_image
        ).pack(
            pady=10
        )

        # -------------------------------------------------
        # FORM NHẬP SẢN PHẨM
        # -------------------------------------------------

        form = tk.Frame(
            self.content
        )

        form.pack(
            pady=20
        )

        self.create_form_row(
            form,
            "Barcode",
            barcode_var,
            0,
            readonly=True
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

        # -------------------------------------------------
        # CONFIRM ADD
        # -------------------------------------------------

        def confirm_add():

            barcode = barcode_var.get().strip()
            name = name_var.get().strip()
            category = category_var.get().strip()
            price_text = price_var.get().strip()
            expiry = expiry_var.get().strip()

            if not barcode:

                messagebox.showwarning(
                    "Missing Barcode",
                    (
                        "Please select a barcode "
                        "image first."
                    )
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
                    (
                        "Please enter all "
                        "product information."
                    )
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

                self.show_home()

            else:

                messagebox.showerror(
                    "Error",
                    "Product could not be added."
                )

        tk.Button(
            self.content,
            text="Confirm Add",
            width=20,
            height=2,
            command=confirm_add
        ).pack(
            pady=15
        )


    # =====================================================
    # UPDATE PRODUCT
    # =====================================================

    def show_update(self):

        self.clear_content()
        self.create_back_button()

        self.create_title(
            "UPDATE PRODUCT"
        )

        barcode_var = tk.StringVar()
        name_var = tk.StringVar()
        category_var = tk.StringVar()
        price_var = tk.StringVar()
        expiry_var = tk.StringVar()

        form = tk.Frame(
            self.content
        )

        form.pack(
            pady=20
        )

        self.create_form_row(
            form,
            "Barcode",
            barcode_var,
            0,
            readonly=True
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

        # -------------------------------------------------
        # CHỌN BARCODE ĐỂ LOAD PRODUCT
        # -------------------------------------------------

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

            barcode, _, _, error = \
                process_barcode_image(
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

            # Điền dữ liệu hiện tại vào form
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

        tk.Button(
            self.content,
            text="Select Barcode Image",
            width=25,
            command=select_image
        ).pack(
            pady=10
        )

        # -------------------------------------------------
        # CONFIRM UPDATE
        # -------------------------------------------------

        def confirm_update():

            barcode = barcode_var.get().strip()

            if not barcode:

                messagebox.showwarning(
                    "Missing Barcode",
                    (
                        "Please select a barcode "
                        "image first."
                    )
                )

                return

            name = name_var.get().strip()
            category = category_var.get().strip()
            expiry = expiry_var.get().strip()

            if (
                not name
                or not category
                or not expiry
            ):

                messagebox.showwarning(
                    "Missing Information",
                    "Please enter all information."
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
                name,
                category,
                price,
                expiry
            )

            if success:

                messagebox.showinfo(
                    "Success",
                    "Product updated successfully."
                )

                self.show_home()

            else:

                messagebox.showerror(
                    "Error",
                    "Product update failed."
                )

        tk.Button(
            self.content,
            text="Confirm Update",
            width=20,
            height=2,
            command=confirm_update
        ).pack(
            pady=15
        )


    # =====================================================
    # DELETE PRODUCT
    # =====================================================

    def show_delete(self):

        self.clear_content()
        self.create_back_button()

        self.create_title(
            "DELETE PRODUCT"
        )

        tk.Label(
            self.content,
            text=(
                "Select the product that you "
                "want to delete."
            ),
            font=("Arial", 12)
        ).pack(
            pady=(0, 10)
        )

        # -------------------------------------------------
        # TABLE FRAME
        # -------------------------------------------------

        table_frame = tk.Frame(
            self.content
        )

        table_frame.pack(
            fill="both",
            expand=True,
            pady=10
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
            height=16,
            selectmode="browse"
        )

        # Tên cột
        tree.heading(
            "barcode",
            text="Barcode"
        )

        tree.heading(
            "name",
            text="Name"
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

        # Kích thước cột
        tree.column(
            "barcode",
            width=150
        )

        tree.column(
            "name",
            width=260
        )

        tree.column(
            "category",
            width=150
        )

        tree.column(
            "price",
            width=110
        )

        tree.column(
            "expiry",
            width=130
        )

        # Scrollbar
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

        # -------------------------------------------------
        # LOAD PRODUCTS
        # -------------------------------------------------

        def load_products():

            # Xóa danh sách hiện tại
            for item in tree.get_children():
                tree.delete(item)

            products = get_all_products()

            for product in products:

                tree.insert(
                    "",
                    "end",
                    values=(
                        product["barcode"],
                        product["name"],
                        product["category"],
                        product["price"],
                        product["expiry_date"]
                    )
                )

        load_products()

        # -------------------------------------------------
        # CONFIRM DELETE
        # -------------------------------------------------

        def confirm_delete():

            selected = tree.selection()

            if not selected:

                messagebox.showwarning(
                    "No Product Selected",
                    (
                        "Please select a product "
                        "first."
                    )
                )

                return

            item = tree.item(
                selected[0]
            )

            values = item["values"]

            barcode = str(
                values[0]
            )

            name = str(
                values[1]
            )

            answer = messagebox.askyesno(
                "Confirm Delete",
                (
                    "Are you sure you want "
                    "to delete:\n\n"
                    f"{name}\n"
                    f"Barcode: {barcode}"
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

                # Refresh table
                load_products()

            else:

                messagebox.showerror(
                    "Error",
                    "Product delete failed."
                )

        tk.Button(
            self.content,
            text="Delete Selected Product",
            width=25,
            height=2,
            command=confirm_delete
        ).pack(
            pady=15
        )


    # =====================================================
    # PRODUCT LIST
    # =====================================================

    def show_product_list(self):

        self.clear_content()
        self.create_back_button()

        self.create_title(
            "PRODUCT LIST"
        )

        table_frame = tk.Frame(
            self.content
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
            height=18
        )

        tree.heading(
            "barcode",
            text="Barcode"
        )

        tree.heading(
            "name",
            text="Name"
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
            width=150
        )

        tree.column(
            "name",
            width=260
        )

        tree.column(
            "category",
            width=150
        )

        tree.column(
            "price",
            width=110
        )

        tree.column(
            "expiry",
            width=130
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

        products = get_all_products()

        for product in products:

            tree.insert(
                "",
                "end",
                values=(
                    product["barcode"],
                    product["name"],
                    product["category"],
                    product["price"],
                    product["expiry_date"]
                )
            )


# =========================================================
# PROGRAM ENTRY POINT
# =========================================================

if __name__ == "__main__":

    app = BarcodeApp()

    app.mainloop()