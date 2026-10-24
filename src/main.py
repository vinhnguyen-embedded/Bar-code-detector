import cv2
import numpy as np
import argparse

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
# HIỂN THỊ 1 SẢN PHẨM
# =========================================================

def print_product(product):
    """
    Hiển thị thông tin một sản phẩm ra terminal.
    """

    if product is None:
        print("-------------------------------")
        print("PRODUCT NOT FOUND")
        print("-------------------------------")
        return

    print("-------------------------------")
    print("PRODUCT INFORMATION")
    print("-------------------------------")

    print(f"Barcode     : {product['barcode']}")
    print(f"Name        : {product['name']}")
    print(f"Category    : {product['category']}")
    print(f"Price       : {product['price']} VND")
    print(f"Expiry date : {product['expiry_date']}")

    print("-------------------------------")


# =========================================================
# HIỂN THỊ TOÀN BỘ SẢN PHẨM
# =========================================================

def list_products():
    """
    Lấy và hiển thị toàn bộ sản phẩm.
    """

    products = get_all_products()

    if not products:
        print("Database is empty.")
        return

    print("=" * 95)

    print(
        f"{'BARCODE':<16}"
        f"{'NAME':<32}"
        f"{'CATEGORY':<18}"
        f"{'PRICE':<14}"
        f"{'EXPIRY DATE':<15}"
    )

    print("=" * 95)

    for product in products:
        print(
            f"{product['barcode']:<16}"
            f"{product['name']:<32}"
            f"{product['category']:<18}"
            f"{product['price']:<14}"
            f"{product['expiry_date']:<15}"
        )

    print("=" * 95)


# =========================================================
# THÊM SẢN PHẨM
# =========================================================

def add_product_interactive():
    """
    Nhập thông tin sản phẩm từ terminal
    rồi thêm vào database.
    """

    print("-------------------------------")
    print("ADD PRODUCT")
    print("-------------------------------")

    barcode = input("Barcode     : ").strip()
    name = input("Name        : ").strip()
    category = input("Category    : ").strip()

    try:
        price = int(
            input("Price       : ").strip()
        )

    except ValueError:
        print("ERROR: Price must be a number.")
        return

    expiry_date = input(
        "Expiry date (YYYY-MM-DD): "
    ).strip()

    success = add_product(
        barcode,
        name,
        category,
        price,
        expiry_date
    )

    if success:
        print("Product added successfully.")
    else:
        print(
            "ERROR: Product could not be added."
        )
        print(
            "The barcode may already exist."
        )


# =========================================================
# CẬP NHẬT SẢN PHẨM
# =========================================================

def update_product_interactive(barcode):
    """
    Cập nhật sản phẩm.

    Nếu để trống một trường thì giữ lại
    giá trị cũ.
    """

    product = get_product_by_barcode(
        barcode
    )

    if product is None:
        print_product(None)
        return

    print("CURRENT PRODUCT:")
    print_product(product)

    print()
    print("Enter new information.")
    print("Press Enter to keep old value.")
    print()

    name = input(
        f"Name [{product['name']}]: "
    ).strip()

    category = input(
        f"Category [{product['category']}]: "
    ).strip()

    price_input = input(
        f"Price [{product['price']}]: "
    ).strip()

    expiry_date = input(
        f"Expiry date [{product['expiry_date']}]: "
    ).strip()

    # Nếu bỏ trống -> giữ giá trị cũ

    if not name:
        name = product["name"]

    if not category:
        category = product["category"]

    if not expiry_date:
        expiry_date = product["expiry_date"]

    if price_input:
        try:
            price = int(price_input)

        except ValueError:
            print("ERROR: Price must be a number.")
            return

    else:
        price = product["price"]

    success = update_product(
        barcode,
        name,
        category,
        price,
        expiry_date
    )

    if success:
        print("Product updated successfully.")
    else:
        print("Product update failed.")


# =========================================================
# XÓA SẢN PHẨM
# =========================================================

def delete_product_interactive(barcode):
    """
    Xóa sản phẩm theo barcode.
    """

    product = get_product_by_barcode(
        barcode
    )

    if product is None:
        print_product(None)
        return

    print("PRODUCT TO DELETE:")
    print_product(product)

    confirm = input(
        "Delete this product? (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("Delete cancelled.")
        return

    success = delete_product(
        barcode
    )

    if success:
        print("Product deleted successfully.")
    else:
        print("Product delete failed.")


# =========================================================
# SCAN BARCODE TỪ ẢNH
# =========================================================

def scan_image(image_path):
    """
    Đọc ảnh
    -> detect
    -> decode
    -> tìm trong database
    -> hiển thị kết quả.
    """

    # =====================================================
    # 1. ĐỌC ẢNH
    # =====================================================

    image = cv2.imread(
        image_path
    )

    if image is None:
        print(
            f"ERROR: Cannot open image: {image_path}"
        )
        return

    # =====================================================
    # 2. DETECTION
    # =====================================================

    box, _ = detect_barcode(
        image
    )

    if box is None:
        print("Detection: FAILED")
        print("Barcode was not found.")
        return

    print("Detection: OK")

    # =====================================================
    # 3. DECODING
    # =====================================================

    data, barcode_type, crop = decode_barcode(
        image,
        box
    )

    if data is None:

        print("Decode: FAILED")

        print(
            "Barcode region was detected, "
            "but its data could not be decoded."
        )

    else:

        print("Decode: OK")
        print("---------------------")
        print(f"Type : {barcode_type}")
        print(f"Data : {data}")
        print("---------------------")

        # =================================================
        # 4. TRA DATABASE
        # =================================================

        product = get_product_by_barcode(
            data
        )

        print_product(
            product
        )

    # =====================================================
    # 5. VẼ BOUNDING BOX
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

    # Nếu decode thành công
    # thì ghi barcode lên ảnh

    if data is not None:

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

    # =====================================================
    # 6. HIỂN THỊ ẢNH
    # =====================================================

    cv2.namedWindow(
        "Barcode Result",
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        "Barcode Result",
        900,
        700
    )

    cv2.imshow(
        "Barcode Result",
        image
    )

    # Nếu decoder dùng fallback crop
    # thì hiện vùng crop

    if crop is not None:

        cv2.namedWindow(
            "Barcode Crop Sent To Decoder",
            cv2.WINDOW_NORMAL
        )

        cv2.resizeWindow(
            "Barcode Crop Sent To Decoder",
            800,
            300
        )

        cv2.imshow(
            "Barcode Crop Sent To Decoder",
            crop
        )

    cv2.waitKey(0)
    cv2.destroyAllWindows()


# =========================================================
# MAIN
# =========================================================

def main():

    # Chỉ đảm bảo bảng tồn tại.
    # Không seed dữ liệu lại mỗi lần chạy.
    init_db()

    parser = argparse.ArgumentParser(
        description="Barcode Product Management"
    )

    # Chỉ được chọn một chức năng mỗi lần chạy
    group = parser.add_mutually_exclusive_group(
        required=True
    )

    # Scan ảnh
    group.add_argument(
        "-i",
        "--image",
        help="Scan barcode from image"
    )

    # Xem database
    group.add_argument(
        "--list",
        action="store_true",
        help="List all products"
    )

    # Thêm sản phẩm
    group.add_argument(
        "--add",
        action="store_true",
        help="Add new product"
    )

    # Update theo barcode
    group.add_argument(
        "--update",
        metavar="BARCODE",
        help="Update product by barcode"
    )

    # Delete theo barcode
    group.add_argument(
        "--delete",
        metavar="BARCODE",
        help="Delete product by barcode"
    )

    args = parser.parse_args()

    # =====================================================
    # ĐIỀU PHỐI CHỨC NĂNG
    # =====================================================

    if args.image:

        scan_image(
            args.image
        )

    elif args.list:

        list_products()

    elif args.add:

        add_product_interactive()

    elif args.update:

        update_product_interactive(
            args.update
        )

    elif args.delete:

        delete_product_interactive(
            args.delete
        )


if __name__ == "__main__":
    main()