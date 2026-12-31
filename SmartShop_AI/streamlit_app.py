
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
    page_title="SmartShop AI | Online Shopping",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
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
    con.commit()
    return con


# ==========================================
# SESSION STATE
# ==========================================

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "chat" not in st.session_state:
    st.session_state.chat = []

if "page_nav" not in st.session_state:
    st.session_state.page_nav = "Home"


def navigate(page):
    st.session_state.page_nav = page


def add_to_cart(product_id, quantity=1):
    current = st.session_state.cart.get(product_id, 0)
    st.session_state.cart[product_id] = min(20, current + quantity)


def money(amount):
    return f"PKR {amount:,.0f}"


def product_image(product):
    path = IMAGE_DIR / product["image"]
    if path.exists():
        st.image(str(path), use_container_width=True)
    else:
        st.markdown(
            '<div class="image-placeholder">🛍️<br>Product Image</div>',
            unsafe_allow_html=True
        )


# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f5f7fc;
    color: #172033;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: #111c35;
    border-right: 1px solid #263654;
}

[data-testid="stSidebar"] * {
    color: #f1f5ff;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: #1b2947;
    border-radius: 10px;
    padding: 10px 13px;
    margin-bottom: 7px;
    transition: 0.2s;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #29416d;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-weight: 600;
}

[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: 5px;
}

.brand-title {
    color: white;
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 2px;
}

.brand-subtitle {
    color: #a9b9d5;
    font-size: 12px;
    margin-bottom: 30px;
}

.sidebar-label {
    color: #8fa5ca;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin: 20px 0 12px 5px;
}

.sidebar-note {
    background: #1b2947;
    padding: 17px;
    border-radius: 12px;
    color: #d7e3fa;
    font-size: 13px;
    margin-top: 30px;
    line-height: 1.6;
}

.hero {
    background: linear-gradient(115deg, #101d3b, #234e91, #3279ca);
    border-radius: 22px;
    padding: 45px 42px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 42px;
    font-weight: 800;
    color: white;
    margin-bottom: 12px;
}

.hero p {
    color: #e0ecff;
    font-size: 16px;
    line-height: 1.7;
}

.hero-tag {
    color: #b9d9ff;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 15px;
}

.section-title {
    font-size: 25px;
    font-weight: 800;
    color: #172b50;
    margin-top: 24px;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #75829a;
    font-size: 14px;
    margin-bottom: 20px;
}

.product-card {
    background: white;
    border: 1px solid #e6ebf3;
    border-radius: 16px;
    padding: 17px;
    margin-bottom: 15px;
    box-shadow: 0 5px 18px rgba(26, 45, 80, 0.045);
}

.product-card h3 {
    color: #172b50;
    font-size: 17px;
    margin: 12px 0 5px 0;
}

.product-category {
    display: inline-block;
    background: #eaf2ff;
    color: #2864b1;
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
}

.product-description {
    color: #77839a;
    font-size: 13px;
    min-height: 40px;
    line-height: 1.5;
}

.product-price {
    color: #205ba8;
    font-size: 20px;
    font-weight: 800;
    margin: 10px 0;
}

.image-placeholder {
    background: #eaf0fa;
    color: #54719e;
    height: 180px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 30px;
}

.metric-card {
    background: white;
    border: 1px solid #e5eaf2;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
}

.metric-number {
    font-size: 25px;
    font-weight: 800;
    color: #225da9;
}

.metric-label {
    color: #75829a;
    font-size: 12px;
}

.info-panel {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 15px;
}

.chat-intro {
    background: linear-gradient(110deg, #14284c, #2865ad);
    color: white;
    padding: 23px;
    border-radius: 16px;
    margin-bottom: 22px;
}

.chat-intro h3 {
    color: white;
    margin: 0 0 7px 0;
}

.chat-intro p {
    color: #dceaff;
    margin: 0;
}

.footer {
    text-align: center;
    color: #8792a7;
    font-size: 12px;
    padding: 30px 0 10px 0;
}

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    border: 1px solid #d9e2ef;
    transition: 0.2s;
}

.stButton > button[kind="primary"] {
    background: #2467b7;
    border-color: #2467b7;
    color: white;
}

.stButton > button:hover {
    border-color: #2467b7;
    color: #2467b7;
}

[data-testid="stForm"] {
    background: white;
    border: 1px solid #e4eaf2;
    border-radius: 15px;
    padding: 22px;
}

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #e7edf5;
    border-radius: 14px;
    padding: 12px;
}

[data-testid="stImage"] img {
    border-radius: 12px;
    object-fit: cover;
}

hr {
    border-color: #e4eaf2;
}

@media(max-width: 768px) {
    .hero {
        padding: 28px 22px;
    }
    .hero h1 {
        font-size: 30px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="brand-title">🛍️ SmartShop AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-subtitle">YOUR SMART SHOPPING DESTINATION</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-label">MAIN MENU</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        ["Home", "Shop", "AI Assistant", "My Cart", "Support"],
        format_func=lambda x: {
            "Home": "🏠   Home",
            "Shop": "🛍️   Shop",
            "AI Assistant": "🤖   AI Assistant",
            "My Cart": f"🛒   My Cart ({sum(st.session_state.cart.values())})",
            "Support": "💬   Support"
        }[x],
        key="page_nav",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-label">YOUR SHOPPING</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="sidebar-note">
            <b>✨ Smart shopping made simple</b><br><br>
            Explore quality products, get shopping suggestions
            and enjoy a convenient shopping experience.
            <br><br>
            <b>Products available:</b> {len(PRODUCTS)}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-label">CUSTOMER CARE</div>',
        unsafe_allow_html=True
    )

    if st.button("💬 Contact Support", use_container_width=True):
        navigate("Support")
        st.rerun()

    st.markdown(
        '<div style="color:#8fa5ca;font-size:11px;margin-top:35px;">© 2026 SMARTSHOP AI</div>',
        unsafe_allow_html=True
    )


# ==========================================
# PAGE: HOME
# ==========================================

if page == "Home":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">WELCOME TO SMARTSHOP AI</div>
        <h1>Shopping made smarter.</h1>
        <p>
            Discover amazing products, explore your favourite categories
            and get intelligent shopping assistance.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-number">06+</div>
            <div class="metric-label">Featured Products</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-number">03</div>
            <div class="metric-label">Shopping Categories</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-number">AI</div>
            <div class="metric-label">Shopping Assistance</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Explore Our Store</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Find products for your everyday needs.</div>',
                unsafe_allow_html=True)

    categories = st.columns(3)

    category_info = [
        ("💻", "Electronics", "Technology and smart gadgets"),
        ("🎒", "Accessories", "Useful everyday essentials"),
        ("🏠", "Home", "Comfort and home essentials")
    ]

    for col, (emoji, name, desc) in zip(categories, category_info):
        with col:
            with st.container(border=True):
                st.markdown(f"## {emoji} {name}")
                st.caption(desc)
                if st.button("Explore category", key=f"home_{name}",
                             use_container_width=True):
                    st.session_state["shop_category"] = name
                    navigate("Shop")
                    st.rerun()

    st.markdown('<div class="section-title">Featured Products</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Popular picks from our store.</div>',
                unsafe_allow_html=True)

    cols = st.columns(3)

    for i, product in enumerate(PRODUCTS[:3]):
        with cols[i]:
            with st.container(border=True):
                product_image(product)
                st.markdown(
                    f'<span class="product-category">{product["category"]}</span>',
                    unsafe_allow_html=True
                )
                st.markdown(f"### {product['name']}")
                st.markdown(
                    f'<div class="product-price">{money(product["price"])}</div>',
                    unsafe_allow_html=True
                )
                st.caption(product["description"])

                if st.button("🛒 Add to Cart", key=f"home_add_{product['id']}",
                             use_container_width=True, type="primary"):
                    add_to_cart(product["id"])
                    st.success("Added to cart!")

    st.markdown("""
    <div class="info-panel">
        <h3>🤖 Need help choosing?</h3>
        <p>Our SmartShop assistant can help you explore products
        and find suitable options.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Chat with SmartShop AI", type="primary"):
        navigate("AI Assistant")
        st.rerun()


# ==========================================
# PAGE: SHOP
# ==========================================

elif page == "Shop":

    st.markdown('<div class="section-title">Discover Our Products</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Browse, search and find what you need.</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])

    with col1:
        search = st.text_input(
            "Search products",
            placeholder="🔍 Search headphones, watches, bags..."
        )

    with col2:
        category_options = ["All", "Electronics", "Accessories", "Home"]
        default_category = st.session_state.get("shop_category", "All")

        if default_category not in category_options:
            default_category = "All"

        category = st.selectbox(
            "Product category",
            category_options,
            index=category_options.index(default_category)
        )

    sort = st.selectbox(
        "Sort products",
        ["Default", "Price: Low to High", "Price: High to Low", "Name: A to Z"]
    )

    filtered = [
        p for p in PRODUCTS
        if search.lower() in p["name"].lower()
        or search.lower() in p["description"].lower()
        if category == "All" or p["category"] == category
    ]

    if sort == "Price: Low to High":
        filtered.sort(key=lambda p: p["price"])
    elif sort == "Price: High to Low":
        filtered.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "Name: A to Z":
        filtered.sort(key=lambda p: p["name"])

    st.caption(f"Showing {len(filtered)} product(s)")

    if not filtered:
        st.warning("No products found. Try another search.")
    else:
        cols = st.columns(3)

        for i, product in enumerate(filtered):
            with cols[i % 3]:
                with st.container(border=True):

                    product_image(product)

                    st.markdown(
                        f'<span class="product-category">{product["category"]}</span>',
                        unsafe_allow_html=True
                    )

                    st.markdown(f"### {product['name']}")
                    st.caption(product["description"])

                    st.markdown(
                        f'<div class="product-price">{money(product["price"])}</div>',
                        unsafe_allow_html=True
                    )

                    quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        max_value=20,
                        value=1,
                        key=f"shop_qty_{product['id']}"
                    )

                    if st.button(
                        "🛒 Add to Cart",
                        key=f"shop_add_{product['id']}",
                        use_container_width=True,
                        type="primary"
                    ):
                        add_to_cart(product["id"], quantity)
                        st.success("Product added to your cart!")


# ==========================================
# PAGE: AI ASSISTANT
# ==========================================

elif page == "AI Assistant":

    st.markdown("""
    <div class="chat-intro">
        <h3>🤖 SmartShop AI Assistant</h3>
        <p>Your shopping helper. Ask about products, recommendations,
        orders, delivery and returns.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("### 💡 What can I help you with?")
        st.caption("Try asking one of these questions.")

        suggestions = [
            "Recommend a product",
            "What headphones do you have?",
            "Tell me about returns",
            "How can I track my order?"
        ]

        suggestion_cols = st.columns(2)

        for i, suggestion in enumerate(suggestions):
            with suggestion_cols[i % 2]:
                if st.button(suggestion, key=f"suggestion_{i}",
                             use_container_width=True):
                    st.session_state.chat.append(("user", suggestion))
                    st.rerun()

    for role, message in st.session_state.chat:
        with st.chat_message(role):
            st.write(message)

    prompt = st.chat_input("Ask SmartShop AI something...")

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
                "I recommend our Wireless Headphones for PKR 7,999 "
                "or Bluetooth Speaker for PKR 3,999. "
                "You can explore both in our Shop."
            )

        elif "watch" in msg:
            answer = "Our Smart Watch is available for PKR 11,999."

        elif "backpack" in msg or "bag" in msg:
            answer = "Our Everyday Backpack is available for PKR 4,499."

        elif "speaker" in msg:
            answer = "Our Bluetooth Speaker is available for PKR 3,999."

        elif "lamp" in msg:
            answer = "Our Desk Lamp is available for PKR 2,700."

        elif "mug" in msg:
            answer = "Our Travel Mug is available for PKR 1,875."

        elif any(word in msg for word in [
            "price", "product", "catalog"
        ]):
            answer = (
                "Visit the Shop section to explore products, "
                "search and filter by category."
            )

        else:
            answer = (
                "Welcome to SmartShop! I can help you with products, "
                "recommendations, orders, delivery, returns and refunds. "
                "What would you like to know?"
            )

        st.session_state.chat.append(("assistant", answer))
        st.rerun()

    if st.session_state.chat:
        if st.button("Clear conversation"):
            st.session_state.chat = []
            st.rerun()


# ==========================================
# PAGE: MY CART
# ==========================================

elif page == "My Cart":

    st.markdown('<div class="section-title">🛒 My Shopping Cart</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Review your selected products and order details.</div>',
                unsafe_allow_html=True)

    if not st.session_state.cart:

        with st.container(border=True):
            st.markdown("## 🛍️ Your cart is empty")
            st.write("You haven't added any products yet.")
            if st.button("Explore Products", type="primary"):
                navigate("Shop")
                st.rerun()

    else:

        total = 0
        order_items = []

        left, right = st.columns([2, 1])

        with left:

            st.markdown("### Your selected items")

            for product_id, quantity in list(st.session_state.cart.items()):

                product = next(
                    p for p in PRODUCTS if p["id"] == product_id
                )

                subtotal = product["price"] * quantity
                total += subtotal

                with st.container(border=True):

                    image_col, detail_col = st.columns([1, 3])

                    with image_col:
                        product_image(product)

                    with detail_col:
                        st.markdown(f"### {product['name']}")
                        st.caption(product["category"])
                        st.write(f"Unit price: {money(product['price'])}")

                        new_quantity = st.number_input(
                            "Quantity",
                            min_value=1,
                            max_value=20,
                            value=quantity,
                            key=f"cart_quantity_{product_id}"
                        )

                        if new_quantity != quantity:
                            st.session_state.cart[product_id] = new_quantity
                            st.rerun()

                        if st.button(
                            "Remove item",
                            key=f"remove_{product_id}"
                        ):
                            del st.session_state.cart[product_id]
                            st.rerun()

                order_items.append(f"{product['name']} x{quantity}")

        with right:

            st.markdown("### Order Summary")

            with st.container(border=True):

                st.write(f"Products: {len(st.session_state.cart)}")
                st.write(f"Subtotal: {money(total)}")
                st.write("Delivery: Calculated separately")

                st.divider()

                st.markdown(f"## {money(total)}")
                st.caption("Total product amount")

                customer = st.text_input(
                    "Customer name",
                    placeholder="Enter your name"
                )

                if st.button(
                    "Place Demo Order",
                    type="primary",
                    use_container_width=True
                ):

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
# PAGE: SUPPORT
# ==========================================

elif page == "Support":

    st.markdown('<div class="section-title">💬 Customer Support</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">We are here to help you with your shopping experience.</div>',
                unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <h2>📦</h2>
            <b>Order Help</b>
            <div class="metric-label">Order and delivery questions</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card">
            <h2>↩️</h2>
            <b>Returns</b>
            <div class="metric-label">Returns and refunds assistance</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <h2>💬</h2>
            <b>Customer Care</b>
            <div class="metric-label">General questions and help</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Send us a support request")

    with st.form("support_form"):

        name = st.text_input("Your Name", placeholder="Enter your full name")
        email = st.text_input("Your Email", placeholder="example@email.com")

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

        message = st.text_area(
            "Your Message",
            placeholder="Describe how we can help you..."
        )

        submitted = st.form_submit_button(
            "Submit Support Request",
            use_container_width=True,
            type="primary"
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
                        name.strip()[:100],
                        email.strip()[:150],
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

st.markdown("""
<div class="footer">
    <b>🛍️ SmartShop AI</b><br>
    Shop Smarter. Live Better.<br><br>
    © 2026 SmartShop AI. All rights reserved.
</div>
""", unsafe_allow_html=True)
