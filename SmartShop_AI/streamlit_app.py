
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import datetime

# ==========================================
# CONFIGURATION
# ==========================================

BASE = Path(__file__).resolve().parent
IMAGE_DIR = BASE / "app" / "static" / "images"
DATA_DIR = BASE / "data"
DB_PATH = DATA_DIR / "smartshop.db"

st.set_page_config(
    page_title="SmartShop AI",
    page_icon="🛍️",
    layout="wide"
)

DATA_DIR.mkdir(exist_ok=True)

# ==========================================
# PRODUCTS
# ==========================================

PRODUCTS = [
    {
        "id": 1,
        "name": "Wireless Headphones",
        "category": "Electronics",
        "price": 7999,
        "description": "Noise-isolating headphones with 30-hour battery life.",
        "image": "Wireless headphones.jpg"
    },
    {
        "id": 2,
        "name": "Smart Watch",
        "category": "Electronics",
        "price": 11999,
        "description": "Fitness tracking, notifications and water resistance.",
        "image": "smart watch.jpg"
    },
    {
        "id": 3,
        "name": "Everyday Backpack",
        "category": "Accessories",
        "price": 4499,
        "description": "Lightweight backpack with laptop compartment.",
        "image": "everyday backpack.jpg"
    },
    {
        "id": 4,
        "name": "Bluetooth Speaker",
        "category": "Electronics",
        "price": 3999,
        "description": "Portable speaker with rich sound and 12-hour playtime.",
        "image": "bluetooth speaker.jpg"
    },
    {
        "id": 5,
        "name": "Desk Lamp",
        "category": "Home",
        "price": 2700,
        "description": "Adjustable LED desk lamp with touch controls.",
        "image": "desk lamp.jpg"
    },
    {
        "id": 6,
        "name": "Travel Mug",
        "category": "Home",
        "price": 1875,
        "description": "Insulated stainless-steel mug for hot and cold drinks.",
        "image": "travel mug.jpg"
    }
]

# ==========================================
# DATABASE
# ==========================================

def get_connection():
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT,
            items TEXT,
            total REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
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
    return con


# ==========================================
# SESSION STATE
# ==========================================

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "chat" not in st.session_state:
    st.session_state.chat = []

# ==========================================
# HEADER
# ==========================================

st.title("🛍️ SmartShop AI")
st.caption("Shop smarter with intelligent shopping assistance.")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Shop", "AI Assistant", "My Cart", "Support"]
)

st.sidebar.divider()
st.sidebar.info("Smart shopping made simple.")

# ==========================================
# HOME
# ==========================================

if page == "Home":

    st.title("Welcome to SmartShop AI")
    st.subheader("Discover products. Shop smarter.")

    st.write(
        "Explore electronics, accessories and home essentials "
        "with your personal shopping assistant."
    )

    if st.button("Explore Products"):
        st.session_state.page = "Shop"
        st.rerun()

    st.divider()
    st.subheader("Featured Products")

    cols = st.columns(3)

    for i, product in enumerate(PRODUCTS[:3]):
        with cols[i]:
            image = IMAGE_DIR / product["image"]

            if image.exists():
                st.image(str(image), use_container_width=True)

            st.markdown(f"**{product['name']}**")
            st.write(f"PKR {product['price']:,}")
            st.caption(product["description"])

# ==========================================
# SHOP
# ==========================================

elif page == "Shop":

    st.title("Our Products")

    search = st.text_input("🔍 Search products")

    category = st.selectbox(
        "Select category",
        ["All", "Electronics", "Accessories", "Home"]
    )

    filtered = [
        p for p in PRODUCTS
        if (
            search.lower() in p["name"].lower()
            or search.lower() in p["description"].lower()
        )
        and (
            category == "All"
            or p["category"] == category
        )
    ]

    if not filtered:
        st.warning("No products found.")

    cols = st.columns(3)

    for i, product in enumerate(filtered):
        with cols[i % 3]:

            image = IMAGE_DIR / product["image"]

            if image.exists():
                st.image(str(image), use_container_width=True)

            st.subheader(product["name"])
            st.caption(product["category"])
            st.write(product["description"])
            st.markdown(f"### PKR {product['price']:,}")

            quantity = st.number_input(
                f"Quantity - {product['id']}",
                min_value=1,
                max_value=20,
                value=1,
                key=f"qty_{product['id']}"
            )

            if st.button(
                "Add to Cart",
                key=f"add_{product['id']}",
                use_container_width=True
            ):
                current = st.session_state.cart.get(
                    product["id"], 0
                )
                st.session_state.cart[product["id"]] = min(
                    20, current + quantity
                )
                st.success("Added to cart!")

# ==========================================
# AI ASSISTANT
# ==========================================

elif page == "AI Assistant":

    st.title("🤖 SmartShop AI Assistant")

    st.write(
        "Ask questions about products, recommendations, "
        "orders, delivery, returns and refunds."
    )

    for role, message in st.session_state.chat:
        with st.chat_message(role):
            st.write(message)

    prompt = st.chat_input("Ask SmartShop AI...")

    if prompt:

        st.session_state.chat.append(("user", prompt))

        msg = prompt.lower()

        if "return" in msg or "refund" in msg:
            answer = (
                "Our return window is 14 days from delivery. "
                "Please submit a support ticket with your order details."
            )

        elif "order" in msg or "track" in msg or "delivery" in msg:
            answer = (
                "For order assistance, please submit a support "
                "ticket under Order & Delivery."
            )

        elif any(word in msg for word in [
            "recommend", "suggest", "headphone"
        ]):
            answer = (
                "Try our Wireless Headphones for PKR 7,999 "
                "or Bluetooth Speaker for PKR 3,999."
            )

        elif any(word in msg for word in [
            "price", "product", "catalog"
        ]):
            answer = (
                "Visit the Shop section to explore products, "
                "search and filter by category."
            )

        else:
            answer = (
                "Welcome to SmartShop support! I can help with "
                "products, recommendations, orders, delivery, "
                "returns and refunds."
            )

        st.session_state.chat.append(("assistant", answer))
        st.rerun()

# ==========================================
# CART
# ==========================================

elif page == "My Cart":

    st.title("🛒 My Shopping Cart")

    total = 0
    order_items = []

    if not st.session_state.cart:
        st.info("Your cart is empty.")

    else:

        for product_id, quantity in list(
            st.session_state.cart.items()
        ):

            product = next(
                p for p in PRODUCTS if p["id"] == product_id
            )

            subtotal = product["price"] * quantity
            total += subtotal

            col1, col2, col3 = st.columns([3, 1, 1])

            col1.write(product["name"])
            col2.write(f"Qty: {quantity}")
            col3.write(f"PKR {subtotal:,}")

            order_items.append(
                f"{product['name']} x{quantity}"
            )

            if st.button(
                f"Remove {product['name']}",
                key=f"remove_{product_id}"
            ):
                del st.session_state.cart[product_id]
                st.rerun()

        st.divider()
        st.subheader(f"Total: PKR {total:,}")

        customer = st.text_input("Customer name")

        if st.button("Place Demo Order", use_container_width=True):

            if not customer.strip():
                st.error("Please enter your name.")

            else:

                con = get_connection()

                cur = con.execute(
                    """
                    INSERT INTO orders
                    (customer, items, total)
                    VALUES (?, ?, ?)
                    """,
                    (
                        customer.strip()[:100],
                        ", ".join(order_items),
                        total
                    )
                )

                order_id = cur.lastrowid
                con.commit()
                con.close()

                st.session_state.cart = {}

                st.success(
                    f"Order #{order_id} placed successfully!"
                )
                st.rerun()

# ==========================================
# CUSTOMER SUPPORT
# ==========================================

elif page == "Support":

    st.title("📩 Contact Our Support Team")

    st.write(
        "Have a question or need assistance? "
        "Submit your support request."
    )

    with st.form("support_form"):

        name = st.text_input("Your Name")
        email = st.text_input("Your Email")

        topic = st.selectbox(
            "Support Topic",
            [
                "General Inquiry",
                "Order & Delivery",
                "Returns & Refunds",
                "Product Information",
                "Technical Support"
            ]
        )

        message = st.text_area("Your Message")

        submitted = st.form_submit_button(
            "Submit Support Request"
        )

        if submitted:

            if not all([
                name.strip(),
                email.strip(),
                message.strip()
            ]):
                st.error("Please complete all fields.")

            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")

            else:

                con = get_connection()

                cur = con.execute(
                    """
                    INSERT INTO tickets
                    (name, email, topic, message)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        name.strip(),
                        email.strip(),
                        topic,
                        message.strip()
                    )
                )

                ticket_id = cur.lastrowid
                con.commit()
                con.close()

                st.success(
                    f"Your support ticket #{ticket_id} "
                    "has been submitted successfully!"
                )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "© 2026 SmartShop AI | Shop Smarter, Live Better."
)
