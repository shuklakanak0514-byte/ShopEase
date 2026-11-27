from flask import Flask, jsonify, request, send_from_directory
from pathlib import Path
import sqlite3, json

BASE = Path(__file__).resolve().parent
DB = BASE / "shopease.db"
app = Flask(__name__, static_folder="static")

PRODUCTS = [
 {"id":1,"name":"Classic Sneakers","category":"Fashion","price":1499,"description":"Everyday comfort with a clean, versatile look.","image":"https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=800&q=80"},
 {"id":2,"name":"Minimal Backpack","category":"Accessories","price":999,"description":"A practical backpack for college and travel.","image":"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=800&q=80"},
 {"id":3,"name":"Wireless Headphones","category":"Electronics","price":2199,"description":"Enjoy your favourite music wherever you go.","image":"https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=80"},
 {"id":4,"name":"Everyday Watch","category":"Accessories","price":1799,"description":"A simple design for every occasion.","image":"https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80"},
 {"id":5,"name":"Cotton T-Shirt","category":"Fashion","price":599,"description":"A soft, comfortable wardrobe essential.","image":"https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80"},
 {"id":6,"name":"Desk Lamp","category":"Home","price":849,"description":"A warm, minimal lamp for your study space.","image":"https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=800&q=80"}
]

def db_connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db_connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS orders(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          customer_name TEXT NOT NULL, email TEXT NOT NULL,
          items_json TEXT NOT NULL, total REAL NOT NULL,
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

@app.get("/")
def home():
    return send_from_directory(BASE, "index.html")

@app.get("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE / "static", filename)

@app.get("/api/products")
def get_products():
    return jsonify(PRODUCTS)

@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    name, email, items = str(data.get("name","")).strip(), str(data.get("email","")).strip(), data.get("items",[])
    if not name or not email or not isinstance(items,list) or not items:
        return jsonify({"error":"Please enter your name, email and cart items."}), 400

    catalogue = {p["id"]:p for p in PRODUCTS}
    checked, total = [], 0
    for item in items:
        try:
            pid, qty = int(item["id"]), int(item["quantity"])
        except (KeyError, TypeError, ValueError):
            return jsonify({"error":"Invalid cart item."}), 400
        if pid not in catalogue or qty < 1 or qty > 20:
            return jsonify({"error":"Invalid product or quantity."}), 400
        p = catalogue[pid]
        line = p["price"] * qty
        total += line
        checked.append({"id":pid,"name":p["name"],"quantity":qty,"price":p["price"],"line_total":line})

    with db_connect() as con:
        cur = con.execute("INSERT INTO orders(customer_name,email,items_json,total) VALUES(?,?,?,?)",
                          (name,email,json.dumps(checked),total))
        order_id = cur.lastrowid
    return jsonify({"message":"Order placed successfully!","order_id":order_id,"total":total}), 201

@app.get("/api/health")
def health():
    return jsonify({"status":"ok"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
