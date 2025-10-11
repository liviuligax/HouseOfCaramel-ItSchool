# app/database.py
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any

DB_PATH = "products.db"

# ------------------------------------------------------------
# Conexiune
# ------------------------------------------------------------
def connect():
    """
    - Activez FK ca să respect relațiile când șterg/actualizez.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

# ------------------------------------------------------------
# Inițializare DB (schema + seed minim)
# ------------------------------------------------------------
def init_db():
    """
    Creez tabelele dacă nu există și bag seed minim:
    - users (admin/client)
    - products
    - orders (header) + order_items (linii)
    - migrare safe pt. 'status' în orders, dacă lipsește
    """
    conn = connect()
    c = conn.cursor()

    # users: autentificare simplă (username = PK), rol fix (admin/client)
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','client'))
        )
    """)

    # products: catalog cu disponibilitate on/off
    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            available INTEGER NOT NULL DEFAULT 1
        )
    """)

    # orders: antet comandă (sume + status)
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_username TEXT NOT NULL,
            created_at TEXT NOT NULL,
            subtotal REAL NOT NULL,
            tva REAL NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'noua',
            FOREIGN KEY(client_username) REFERENCES users(username) ON DELETE CASCADE
        )
    """)

    # migrare defensivă: dacă 'status' nu e, îl adaug
    try:
        c.execute("ALTER TABLE orders ADD COLUMN status TEXT NOT NULL DEFAULT 'noua'")
    except sqlite3.OperationalError:
        # coloana există deja -> ignor
        pass

    # order_items: liniile comenzii (stochez și numele/price ca să fie snapshot la momentul vânzării)
    c.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER,
            name TEXT NOT NULL,
            qty INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE
        )
    """)

    # seed minim: admin + câteva produse demo (doar dacă baza e goală)
    c.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users(username,password,role) VALUES (?,?,?)",
            ("admin", "1234", "admin")
        )

    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        demo_products = [
            ("Espresso", "cafele", 7.5, 1),
            ("Cappuccino", "cafele", 10.0, 1),
            ("Brioșă ciocolată", "brioșe", 8.0, 1),
            ("Croissant unt", "croissante", 6.5, 1),
            ("Popcorn sărat", "popcorn", 5.0, 1),
            ("Înghețată vanilie", "înghețată", 9.0, 1),
            ("Apă plată", "băuturi", 4.0, 1),
        ]
        c.executemany(
            "INSERT INTO products(name,category,price,available) VALUES (?,?,?,?)",
            demo_products
        )

    conn.commit()
    conn.close()

# ------------------------------------------------------------
# Login
# ------------------------------------------------------------
def verify_login(username: str, password: str):
    """
    Verific credențialele. Returnez dict {username, role} sau None.
    """
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT username, role FROM users WHERE username=? AND password=?",
        (username, password)
    )
    row = c.fetchone()
    conn.close()
    if row:
        return {"username": row[0], "role": row[1]}
    return None

# ------------------------------------------------------------
# Produse
# ------------------------------------------------------------
def fetch_products(only_available: bool = True) -> List[Dict[str, Any]]:
    """
    Lista de produse (filtrabilă după available).
    - normalizez tipurile: price -> float, available -> bool
    """
    conn = connect()
    c = conn.cursor()
    if only_available:
        c.execute("SELECT id, name, category, price, available FROM products WHERE available=1")
    else:
        c.execute("SELECT id, name, category, price, available FROM products")
    rows = c.fetchall()
    conn.close()
    return [
        {"id": r[0], "name": r[1], "category": r[2], "price": float(r[3]), "available": bool(r[4])}
        for r in rows
    ]

def add_product(name: str, category: str, price: float, available: bool = True) -> int:
    """
    Adaug produs în catalog. Returnez id-ul nou.
    """
    conn = connect()
    c = conn.cursor()
    c.execute(
        "INSERT INTO products(name,category,price,available) VALUES (?,?,?,?)",
        (name, category, float(price), 1 if available else 0)
    )
    conn.commit()
    pid = c.lastrowid
    conn.close()
    return pid

def delete_product(product_id: int) -> None:
    """
    Șterg produsul după id.
    """
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()

def set_product_availability(product_id: int, available: bool) -> None:
    """
    Toggle disponibilitate (0/1) pentru produs.
    """
    conn = connect()
    c = conn.cursor()
    c.execute(
        "UPDATE products SET available=? WHERE id=?",
        (1 if available else 0, product_id)
    )
    conn.commit()
    conn.close()

# ------------------------------------------------------------
# Utilizatori (clienți)
# ------------------------------------------------------------
def create_client(username: str, password: str) -> None:
    """
    Creez cont de client (rol fix 'client').
    """
    conn = connect()
    c = conn.cursor()
    c.execute(
        "INSERT INTO users(username,password,role) VALUES (?,?,?)",
        (username, password, "client")
    )
    conn.commit()
    conn.close()

def delete_client(username: str) -> None:
    """
    Șterg clientul după username (doar dacă are rol 'client').
    """
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE username=? AND role='client'", (username,))
    conn.commit()
    conn.close()

def list_clients() -> List[str]:
    """
    Returnez lista de username-uri (clienți), ordonată alfabetic.
    """
    conn = connect()
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE role='client' ORDER BY username")
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]

# ------------------------------------------------------------
# Comenzi
# ------------------------------------------------------------
def create_order(client_username: str, items: list, subtotal: float, tva: float, total: float,
                 created_at: str = None) -> int:
    """
    Creez comandă + linii:
    - orders: client, date, sume, status implicit 'noua'
    - order_items: snapshot produs (id opțional), nume, qty, price
    Returnez order_id.
    """
    if created_at is None:
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = connect()
    c = conn.cursor()

    c.execute(
        "INSERT INTO orders(client_username, created_at, subtotal, tva, total, status) VALUES (?,?,?,?,?,?)",
        (client_username, created_at, float(subtotal), float(tva), float(total), "noua")
    )
    order_id = c.lastrowid

    # pregătesc liniile pentru executemany (performant și curat)
    rows = [
        (order_id, it.get("id"), it["name"], int(it["qty"]), float(it["price"]))
        for it in items
    ]
    c.executemany(
        "INSERT INTO order_items(order_id, product_id, name, qty, price) VALUES (?,?,?,?,?)",
        rows
    )

    conn.commit()
    conn.close()
    return order_id

def fetch_client_orders(username: str) -> List[Dict[str, Any]]:
    """
    Toate comenzile clientului (ultimele primele).
    """
    conn = connect()
    c = conn.cursor()
    c.execute("""
        SELECT id, created_at, subtotal, tva, total, status
        FROM orders
        WHERE client_username=?
        ORDER BY id DESC
    """, (username,))
    rows = c.fetchall()
    conn.close()
    return [
        {
            "order_id": r[0],
            "created_at": r[1],
            "subtotal": float(r[2]),
            "tva": float(r[3]),
            "total": float(r[4]),
            "status": r[5],
        }
        for r in rows
    ]

def fetch_orders_by_username(username: str) -> List[Dict[str, Any]]:
    """
    Alias practic pentru listarea comenzilor unui user (format ușor diferit).
    """
    conn = connect()
    c = conn.cursor()
    c.execute("""
        SELECT id, created_at, subtotal, tva, total, status
        FROM orders
        WHERE client_username=?
        ORDER BY id DESC
    """, (username,))
    rows = c.fetchall()
    conn.close()
    return [
        {"id": r[0], "date": r[1], "subtotal": float(r[2]), "tva": float(r[3]),
         "total": float(r[4]), "status": r[5]}
        for r in rows
    ]

def fetch_order_header(order_id: int) -> Dict[str, Any]:
    """
    Headerul unei comenzi:
    id, client_username, created_at, subtotal, tva, total, status.
    Returnez dict sau {} dacă nu există.
    """
    conn = connect()
    c = conn.cursor()
    c.execute("""
        SELECT id, client_username, created_at, subtotal, tva, total, status
        FROM orders WHERE id=?
    """, (order_id,))
    r = c.fetchone()
    conn.close()
    if not r:
        return {}
    return {
        "id": r[0],
        "client_username": r[1],
        "created_at": r[2],
        "subtotal": float(r[3]),
        "tva": float(r[4]),
        "total": float(r[5]),
        "status": r[6],
    }

def update_order_status(order_id: int, status: str) -> None:
    """
    Schimb statusul comenzii ('noua', '...').
    """
    conn = connect()
    c = conn.cursor()
    c.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()

def update_order_totals(order_id: int, subtotal: float, tva: float, total: float) -> None:
    """
    Actualizez sumele unei comenzi (când ai recalculat în altă parte).
    """
    conn = connect()
    c = conn.cursor()
    c.execute(
        "UPDATE orders SET subtotal=?, tva=?, total=? WHERE id=?",
        (float(subtotal), float(tva), float(total), order_id)
    )
    conn.commit()
    conn.close()

def fetch_order_items(order_id: int) -> List[Dict[str, Any]]:
    """
    Liniile comenzii, ordonate după id (asc).
    """
    conn = connect()
    c = conn.cursor()
    c.execute("""
        SELECT id, product_id, name, qty, price
        FROM order_items
        WHERE order_id=?
        ORDER BY id ASC
    """, (order_id,))
    rows = c.fetchall()
    conn.close()
    return [
        {
            "id": r[0],
            "product_id": (r[1] if r[1] is not None else None),
            "name": r[2],
            "qty": int(r[3]),
            "price": float(r[4]),
        }
        for r in rows
    ]

def delete_order_item(order_item_id: int) -> None:
    """
    Șterg o linie de comandă după id.
    """
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM order_items WHERE id=?", (order_item_id,))
    conn.commit()
    conn.close()

def replace_order_item_with_product(order_item_id: int, new_product_id: int,
                                    new_qty: Optional[int] = None) -> None:
    """
    Înlocuiesc linia de comandă cu un produs din catalog.
    - iau nume/price actuale din products (snapshot corect)
    - dacă dau new_qty, actualizez și cantitatea
    """
    conn = connect()
    c = conn.cursor()

    # validez produsul nou + iau detaliile necesare
    c.execute("SELECT name, price FROM products WHERE id=?", (new_product_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise ValueError("Produsul nou nu există.")
    new_name, new_price = row[0], float(row[1])

    if new_qty is None:
        c.execute("""
            UPDATE order_items
            SET product_id=?, name=?, price=?
            WHERE id=?
        """, (new_product_id, new_name, new_price, order_item_id))
    else:
        c.execute("""
            UPDATE order_items
            SET product_id=?, name=?, price=?, qty=?
            WHERE id=?
        """, (new_product_id, new_name, new_price, int(new_qty), order_item_id))

    conn.commit()
    conn.close()

def recalc_order_totals(order_id: int, tva_rate: float = 0.21) -> None:
    """
    Recalculez subtotal, TVA și total din liniile comenzii.
    - subtotal = sum(qty * price)
    - tva = subtotal * tva_rate (default 21%)
    - total = subtotal + tva
    """
    conn = connect()
    c = conn.cursor()
    c.execute("SELECT qty, price FROM order_items WHERE order_id=?", (order_id,))
    rows = c.fetchall()

    subtotal = round(sum(int(q) * float(p) for (q, p) in rows), 2)
    tva = round(subtotal * float(tva_rate), 2)
    total = round(subtotal + tva, 2)

    c.execute(
        "UPDATE orders SET subtotal=?, tva=?, total=? WHERE id=?",
        (subtotal, tva, total, order_id)
    )
    conn.commit()
    conn.close()
