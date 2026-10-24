import sqlite3
from pathlib import Path


# =========================================================
# ĐƯỜNG DẪN DATABASE
# =========================================================

# src/database.py
# parent       -> src/
# parent.parent -> thư mục gốc project
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "database.db"


# =========================================================
# KẾT NỐI DATABASE
# =========================================================

def connect_db():
    """
    Kết nối tới SQLite database.

    Nếu thư mục data chưa tồn tại -> tự tạo.
    Nếu database.db chưa tồn tại -> SQLite tự tạo.
    """

    DATA_DIR.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # Cho phép lấy dữ liệu theo tên cột
    conn.row_factory = sqlite3.Row

    return conn


# =========================================================
# TẠO BẢNG
# =========================================================

def init_db():
    """
    Tạo bảng products nếu bảng chưa tồn tại.
    """

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            barcode TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price INTEGER,
            expiry_date TEXT
        )
    """)

    conn.commit()
    conn.close()


# =========================================================
# DỮ LIỆU MẪU
# =========================================================

def seed_data():
    """
    Thêm 6 sản phẩm mẫu vào database.

    Barcode và tên sản phẩm là dữ liệu thực tế dùng để test.
    Giá và hạn sử dụng hiện tại là dữ liệu giả định.
    """

    products = [
        (
            "8934637011523",
            "Tương ớt Cholimex",
            "Gia vị",
            18000,
            "2027-08-15"
        ),

        (
            "8936017367169",
            "Xì dầu Tam Thái Tử",
            "Gia vị",
            22000,
            "2027-06-20"
        ),

        (
            "8936103391924",
            "Hạt điều Úc",
            "Đồ ăn vặt",
            65000,
            "2027-03-10"
        ),

        (
            "8936236473023",
            "Nước mắm Nam Ngư pha sẵn",
            "Gia vị",
            35000,
            "2027-09-25"
        ),

        (
            "8934563065249",
            "Muối Hảo Hảo",
            "Gia vị",
            12000,
            "2027-12-01"
        ),

        (
            "8934637212531",
            "Tương cà Cholimex",
            "Gia vị",
            19000,
            "2027-07-18"
        )
    ]

    conn = connect_db()
    cursor = conn.cursor()

    cursor.executemany("""
        INSERT OR IGNORE INTO products (
            barcode,
            name,
            category,
            price,
            expiry_date
        )
        VALUES (?, ?, ?, ?, ?)
    """, products)

    conn.commit()
    conn.close()


# =========================================================
# TÌM SẢN PHẨM THEO BARCODE
# =========================================================

def get_product_by_barcode(barcode):
    """
    Tìm sản phẩm theo barcode.

    Nếu tìm thấy:
        trả về thông tin sản phẩm.

    Nếu không tìm thấy:
        trả về None.
    """

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            barcode,
            name,
            category,
            price,
            expiry_date
        FROM products
        WHERE barcode = ?
    """, (barcode,))

    product = cursor.fetchone()

    conn.close()

    return product


# =========================================================
# HIỂN THỊ THÔNG TIN SẢN PHẨM
# =========================================================

def print_product(product):
    """
    In thông tin sản phẩm ra terminal.
    """

    if product is None:
        print("Product not found.")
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
# TEST DATABASE ĐỘC LẬP
# =========================================================

if __name__ == "__main__":

    # Tạo bảng
    init_db()

    # Thêm dữ liệu mẫu
    seed_data()

    print("Database initialized successfully.")
    print(f"Database path: {DB_PATH}")
    print()

    # Test bằng barcode có trong database
    test_barcode = "8936017367169"

    print(f"Searching barcode: {test_barcode}")

    product = get_product_by_barcode(test_barcode)

    print_product(product)