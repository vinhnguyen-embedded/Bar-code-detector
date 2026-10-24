import sqlite3
from pathlib import Path


# =========================================================
# DATABASE PATH
# =========================================================

# src/database.py
# parent        -> src/
# parent.parent -> thư mục gốc project
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "database.db"


# =========================================================
# CONNECT DATABASE
# =========================================================

def connect_db():
    """
    Kết nối tới SQLite database.

    Nếu thư mục data chưa tồn tại -> tự tạo.
    Nếu database.db chưa tồn tại -> SQLite tự tạo.
    """

    DATA_DIR.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # Cho phép truy cập dữ liệu theo tên cột:
    # product["name"]
    # thay vì product[1]
    conn.row_factory = sqlite3.Row

    return conn


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def init_db():
    """
    Tạo bảng products nếu chưa tồn tại.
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
# SEED DATA
# =========================================================

def seed_data():
    """
    Thêm 6 sản phẩm mẫu ban đầu.

    INSERT OR IGNORE:
    nếu barcode đã tồn tại thì không thêm lại.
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
# CREATE - ADD PRODUCT
# =========================================================

def add_product(barcode, name, category, price, expiry_date):
    """
    Thêm một sản phẩm mới.

    Return:
        True  -> thêm thành công
        False -> barcode đã tồn tại
    """

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO products (
                barcode,
                name,
                category,
                price,
                expiry_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            barcode,
            name,
            category,
            price,
            expiry_date
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        # Thường xảy ra khi barcode bị trùng
        return False

    finally:
        conn.close()


# =========================================================
# READ - FIND PRODUCT BY BARCODE
# =========================================================

def get_product_by_barcode(barcode):
    """
    Tìm một sản phẩm theo barcode.

    Return:
        sqlite3.Row -> nếu tìm thấy
        None        -> nếu không tìm thấy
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
# READ - GET ALL PRODUCTS
# =========================================================

def get_all_products():
    """
    Lấy toàn bộ sản phẩm trong database.

    Return:
        list[sqlite3.Row]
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
        ORDER BY name
    """)

    products = cursor.fetchall()

    conn.close()

    return products


# =========================================================
# UPDATE PRODUCT
# =========================================================

def update_product(
    barcode,
    name,
    category,
    price,
    expiry_date
):
    """
    Cập nhật thông tin sản phẩm dựa trên barcode.

    Barcode được dùng làm ID nên hiện tại không thay đổi barcode.

    Return:
        True  -> tìm thấy và cập nhật
        False -> không tìm thấy barcode
    """

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET
            name = ?,
            category = ?,
            price = ?,
            expiry_date = ?
        WHERE barcode = ?
    """, (
        name,
        category,
        price,
        expiry_date,
        barcode
    ))

    conn.commit()

    updated = cursor.rowcount > 0

    conn.close()

    return updated


# =========================================================
# DELETE PRODUCT
# =========================================================

def delete_product(barcode):
    """
    Xóa sản phẩm dựa trên barcode.

    Return:
        True  -> tìm thấy và xóa
        False -> không tìm thấy barcode
    """

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM products
        WHERE barcode = ?
    """, (barcode,))

    conn.commit()

    deleted = cursor.rowcount > 0

    conn.close()

    return deleted


# =========================================================
# PRINT ONE PRODUCT
# =========================================================

def print_product(product):
    """
    In thông tin một sản phẩm ra terminal.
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
# PRINT ALL PRODUCTS
# =========================================================

def print_all_products():
    """
    In toàn bộ database ra terminal.
    """

    products = get_all_products()

    if not products:
        print("Database is empty.")
        return

    print("=" * 90)
    print(
        f"{'BARCODE':<15}"
        f"{'NAME':<30}"
        f"{'CATEGORY':<18}"
        f"{'PRICE':<12}"
        f"{'EXPIRY DATE':<15}"
    )
    print("=" * 90)

    for product in products:

        print(
            f"{product['barcode']:<15}"
            f"{product['name']:<30}"
            f"{product['category']:<18}"
            f"{product['price']:<12}"
            f"{product['expiry_date']:<15}"
        )

    print("=" * 90)


# =========================================================
# DATABASE TEST
# =========================================================

if __name__ == "__main__":

    # Tạo database + table
    init_db()

    # Thêm dữ liệu ban đầu
    seed_data()

    print("Database initialized successfully.")
    print(f"Database path: {DB_PATH}")
    print()

    # Hiển thị toàn bộ dữ liệu
    print_all_products()