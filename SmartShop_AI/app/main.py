
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import sqlite3
import os
from urllib.parse import quote

# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

BASE = Path(__file__).resolve().parent

DB_PATH = os.getenv("DB_PATH", "/data/smartshop.db")

app = FastAPI(
    title="SmartShop AI",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE / "templates"
)


# ==========================================
# PRODUCT DATABASE
# ==========================================

PRODUCTS = [
    (
        1,
        "Wireless Headphones",
        "Electronics",
        79.99,
        "Noise-isolating headphones with 30-hour battery life.",
        "🎧",
        "Wireless headphones.jpg"
    ),

    (
        2,
        "Smart Watch",
        "Electronics",
        119.00,
        "Fitness tracking, notifications and water resistance.",
        "⌚",
        "smart watch.jpg"
    ),

    (
        3,
        "Everyday Backpack",
        "Accessories",
        44.50,
        "Lightweight backpack with laptop compartment.",
        "🎒",
        "everyday backpack.jpg"
    ),

    (
        4,
        "Bluetooth Speaker",
        "Electronics",
        39.99,
        "Portable speaker with rich sound and 12-hour playtime.",
        "🔊",
        "bluetooth speaker.jpg"
    ),

    (
        5,
        "Desk Lamp",
        "Home",
        27.00,
        "Adjustable LED desk lamp with touch controls.",
        "💡",
        "desk lamp.jpg"
    ),

    (
        6,
        "Travel Mug",
        "Home",
        18.75,
        "Insulated stainless-steel mug for hot and cold drinks.",
        "☕",
        "travel mug.jpg"
    ),
]


# ==========================================
# SQLITE DATABASE
# ==========================================

def db():

    Path(DB_PATH).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    con = sqlite3.connect(DB_PATH)

    con.row_factory = sqlite3.Row

    con.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            topic TEXT,
            message TEXT,
            status TEXT DEFAULT 'Open',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT,
            items TEXT,
            total REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    return con


@app.on_event("startup")
def startup():

    con = db()
    con.close()


# ==========================================
# HOME PAGE
# ==========================================

@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "products": PRODUCTS
        }
    )


# ==========================================
# PRODUCT API
# ==========================================

@app.get("/api/products")
def get_products(
    q: str = "",
    category: str = "All"
):

    rows = [
        p for p in PRODUCTS
        if (
            q.lower() in p[1].lower()
            or q.lower() in p[4].lower()
        )
        and (
            category == "All"
            or p[2] == category
        )
    ]

    return [
        {
            "id": p[0],
            "name": p[1],
            "category": p[2],
            "price": p[3],
            "description": p[4],
            "emoji": p[5],
            "image": (
                f"/static/images/{quote(p[6], safe='')}"
                if p[6]
                else None
            )
        }
        for p in rows
    ]


# ==========================================
# AI SHOPPING ASSISTANT
# ==========================================

@app.post("/api/chat")
async def chat(payload: dict):

    msg = str(
        payload.get("message", "")
    ).lower().strip()

    if not msg:

        answer = "Please enter a message so I can help you."

    elif any(
        word in msg
        for word in ["return", "refund"]
    ):

        answer = (
            "Our return window is 14 days from delivery. "
            "Please submit a support ticket with your "
            "order details and our team will help you."
        )

    elif any(
        word in msg
        for word in ["order", "track", "delivery"]
    ):

        answer = (
            "You can check an order with its order ID. "
            "If you need help with a delayed delivery, "
            "submit a ticket under Order & Delivery."
        )

    elif any(
        word in msg
        for word in ["recommend", "suggest", "headphone"]
    ):

        answer = (
            "For everyday listening, try our Wireless "
            "Headphones ($79.99). For portable sound, "
            "the Bluetooth Speaker ($39.99) is a great option."
        )

    elif any(
        word in msg
        for word in ["price", "product", "catalog"]
    ):

        answer = (
            "You can browse all products in the Shop section. "
            "Use the search box and category filter "
            "to narrow your choices."
        )

    else:

        answer = (
            "Welcome to SmartShop support! "
            "I can help with products, recommendations, "
            "orders, delivery, returns and refunds. "
            "What would you like to know?"
        )

    return {
        "reply": answer
    }


# ==========================================
# SUPPORT TICKET API
# ==========================================

@app.post("/api/tickets")
def create_ticket(payload: dict):

    required = [
        "name",
        "email",
        "topic",
        "message"
    ]

    if not all(
        str(payload.get(k, "")).strip()
        for k in required
    ):

        return JSONResponse(
            {
                "error": "Please complete all fields."
            },
            status_code=400
        )

    con = db()

    cur = con.execute(
        """
        INSERT INTO tickets
        (name, email, topic, message)
        VALUES (?, ?, ?, ?)
        """,
        tuple(
            str(payload[k]).strip()
            for k in required
        )
    )

    con.commit()

    ticket_id = cur.lastrowid

    con.close()

    return {
        "message": "Your support request has been submitted.",
        "ticket_id": ticket_id
    }


# ==========================================
# ORDER / CHECKOUT API
# ==========================================

@app.post("/api/orders")
def create_order(payload: dict):

    items = payload.get("items", [])

    if not isinstance(items, list) or not items:

        return JSONResponse(
            {
                "error": "Your cart is empty."
            },
            status_code=400
        )

    total = 0
    names = []

    for item in items:

        if not isinstance(item, dict):
            continue

        try:
            product_id = int(item.get("id"))
            qty = int(item.get("quantity", 1))
        except (TypeError, ValueError):
            continue

        if qty < 1 or qty > 20:
            continue

        product = next(
            (
                p for p in PRODUCTS
                if p[0] == product_id
            ),
            None
        )

        if product:

            total += product[3] * qty

            names.append(
                f"{product[1]} x{qty}"
            )

    if not names:

        return JSONResponse(
            {
                "error": "No valid products selected."
            },
            status_code=400
        )

    customer = str(
        payload.get("customer", "Guest")
    )[:100]

    con = db()

    cur = con.execute(
        """
        INSERT INTO orders
        (customer, items, total)
        VALUES (?, ?, ?)
        """,
        (
            customer,
            ", ".join(names),
            round(total, 2)
        )
    )

    con.commit()

    order_id = cur.lastrowid

    con.close()

    return {
        "order_id": order_id,
        "total": round(total, 2),
        "message": "Demo order placed successfully."
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "ok",
        "service": "SmartShop AI"
    }