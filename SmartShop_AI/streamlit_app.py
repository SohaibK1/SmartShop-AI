
import streamlit as st
import sqlite3
from pathlib import Path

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

if "next_page" not in st.session_state:
    st.session_state.next_page = None

if "shop_category" not in st.session_state:
    st.session_state.shop_category = "All"


# ==========================================
# NAVIGATION FUNCTION
# ==========================================

def navigate(page):
    st.session_state.next_page = page


# ==========================================
# ADD TO CART
# ==========================================

def add_to_cart(product_id, quantity=1):
    current = st.session_state.cart.get(product_id, 0)
    st.session_state.cart[product_id] = min(20, current + quantity)


# ==========================================
# PRICE FORMAT
# ==========================================

def money(amount):
    return f"PKR {amount:,.0f}"


# ==========================================
# PRODUCT IMAGE
# ==========================================

def product_image(product):
    image_path = IMAGE_DIR / product["image"]

    if image_path.exists():
        st.image(str(image_path), use_container_width=True)
    else:
        st.warning(f"Image not found: {product['image']}")


# ==========================================
# CUSTOM CSS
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
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #111c35;
    border-right: 1px solid #263654;
}

[data-testid="stSidebar"] * {
    color: #f1f5ff;
}

.brand-title {
    font-size: 25px;
    font-weight: 800;
    color: white;
    margin-bottom: 3px;
}

.brand-subtitle {
    color: #a9b9d5;
    font-size: 11px;
    letter-spacing: 1px;
}

.sidebar-label {
    color: #91a8ce;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin: 25px 0 12px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: #1b2947;
    border-radius: 10px;
    padding: 10px 13px;
    margin-bottom: 7px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #29416d;
}

.sidebar-note {
    background: #1b2947;
    padding: 17px;
    border-radius: 12px;
    color: #d7e3fa;
    font-size: 13px;
    line-height: 1.7;
}

/* HEADINGS */

.section-title {
    font-size: 27px;
    font-weight: 800;
    color: #172b50;
    margin-top: 20px;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #75829a;
    font-size: 14px;
    margin-bottom: 22px;
}

/* HERO */

.hero {
    background: linear-gradient(115deg, #101d3b, #234e91, #3279ca);
    border-radius: 22px;
    padding: 48px 42px;
    color: white;
    margin-bottom: 28px;
}

.hero-tag {
    color: #b9d9ff;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero h1 {
    color: white;
    font-size: 43px;
    font-weight: 800;
    margin: 15px 0;
}

.hero p {
    color: #e0ecff;
    font-size: 16px;
    line-height: 1.7;
}

/* PRODUCT IMAGES - FULL IMAGE, NO CROPPING */

[data-testid="stImage"] {
    width: 100%;
    height: 200px;
    display: flex;
    justify-content: center;
    align-items: center;
    background: #ffffff;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stImage"] img {
    width: 100%;
    height: 200px;
    object-fit: contain !important;
    object-position: center center;
    border-radius: 12px;
    background: #ffffff;
}

/* PRODUCT TEXT */

.product-category {
    display: inline-block;
    background: #eaf2ff;
    color: #2864b1;
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    margin-top: 10px;
}

.product-description {
    color: #77839a;
    font-size: 13px;
    line-height: 1.6;
    min-height: 42px;
    margin-top: 5px;
}

.product-price {
    color: #205ba8;
    font-size: 20px;
    font-weight: 800;
    margin: 12px 0;
    min-height: 30px;
}

/* PRODUCT CARDS */

[data-testid="column"] {
    min-width: 0;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 15px;
    border-color: #e3eaf4;
}

/* BUTTONS */

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 42px;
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

/* METRIC CARDS */

.metric-card {
    background: white;
    border: 1px solid #e5eaf2;
    padding: 22px;
    border-radius: 15px;
    text-align: center;
}

.metric-number {
    font-size: 27px;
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

/* CHAT */

.chat-intro {
    background: linear-gradient(110deg, #14284c, #2865ad);
    padding: 25px;
    border-radius: 16px;
    margin-bottom: 22px;
}

.chat-intro h3 {
    color: white;
}

.chat-intro p {
    color: #dceaff;
}

/* FORMS */

[data-testid="stForm"] {
    background: white;
    border: 1px solid #e4eaf2;
    border-radius: 15px;
    padding: 22px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #8792a7;
    font-size: 12px;
    padding: 30px 0 10px;
}

hr {
    border-color: #e4eaf2;
}

/* MOBILE */

@media(max-width: 768px) {
    .hero {
        padding: 28px 22px;
    }

    .hero h1 {
        font-size: 30px;
    }

    [data-testid="stImage"] {
        height: 180px;
    }

    [data-testid="stImage"] img {
        height: 180px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# REUSABLE PRODUCT CARD
# ==========================================

def display_product_card(product, prefix):

    with st.container(border=True):

        product_image(product)

        st.markdown(
            f'<span class="product-category">{product["category"]}</span>',
            unsafe_allow_html=True
        )

        st.markdown(f"### {product['name']}")

        st.markdown(
            f'<div class="product-description">{product["description"]}</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="product-price">{money(product["price"])}</div>',
            unsafe_allow_html=True
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            max_value=20,
            value=1,
            key=f"{prefix}_quantity_{product['id']}"
        )

        if st.button(
            "🛒 Add to Cart",
            key=f"{prefix}_add_{product['id']}",
            use_container_width=True,
            type="primary"
        ):
            add_to_cart(product["id"], quantity)
            st.success("Added to cart!")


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

    # ==========================================
    # NAVIGATION FIX
    # ==========================================

    if "next_page" not in st.session_state:
        st.session_state.next_page = None

    if "page_nav" not in st.session_state:
        st.session_state.page_nav = "Home"

    # Apply navigation before creating the radio widget
    if st.session_state.next_page is not None:
        st.session_state.page_nav = st.session_state.next_page
        st.session_state.next_page = None

    # ==========================================
    # MAIN NAVIGATION
    # ==========================================

    page = st.radio(
        "Navigation",
        ["Home", "Shop", "AI Assistant", "My Cart", "Support"],
        format_func=lambda x: {
            "Home": "🏠  Home",
            "Shop": "🛍️  Shop",
            "AI Assistant": "🤖  AI Assistant",
            "My Cart": f"🛒  My Cart ({sum(st.session_state.cart.values())})",
            "Support": "💬  Support"
        }[x],
        key="page_nav",
        label_visibility="collapsed"
    )

    st.divider()

    # ==========================================
    # SHOPPING INFORMATION
    # ==========================================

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

    # ==========================================
    # CUSTOMER SUPPORT
    # ==========================================

    st.markdown(
        '<div class="sidebar-label">CUSTOMER CARE</div>',
        unsafe_allow_html=True
    )

    if st.button("💬 Contact Support", use_container_width=True):
        navigate("Support")
        st.rerun()

    # ==========================================
    # FOOTER
    # ==========================================

    st.markdown(
        '<div style="color:#91a8ce;font-size:11px;margin-top:35px;">© 2026 SMARTSHOP AI</div>',
        unsafe_allow_html=True
    )


# ==========================================
# HOME PAGE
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

    st.markdown(
        '<div class="section-title">Explore Our Store</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Find products for your everyday needs.</div>',
        unsafe_allow_html=True
    )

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

                if st.button(
                    "Explore Category",
                    key=f"home_{name}",
                    use_container_width=True
                ):
                    st.session_state.shop_category = name
                    navigate("Shop")
                    st.rerun()

    st.markdown(
        '<div class="section-title">Featured Products</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Popular picks from our store.</div>',
        unsafe_allow_html=True
    )

    cols = st.columns(3, gap="medium")

    for col, product in zip(cols, PRODUCTS[:3]):
        with col:
            display_product_card(product, "home")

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
# SHOP PAGE
# ==========================================

elif page == "Shop":

    st.markdown(
        '<div class="section-title">Discover Our Products</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Browse, search and find what you need.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        search = st.text_input(
            "Search Products",
            placeholder="Search headphones, watches, bags..."
        )

    with col2:

        options = ["All", "Electronics", "Accessories", "Home"]

        selected = st.session_state.shop_category

        if selected not in options:
            selected = "All"

        category = st.selectbox(
            "Product Category",
            options,
            index=options.index(selected)
        )

        st.session_state.shop_category = category

    sort = st.selectbox(
        "Sort Products",
        [
            "Default",
            "Price: Low to High",
            "Price: High to Low",
            "Name: A to Z"
        ]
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

        for start in range(0, len(filtered), 3):

            row_products = filtered[start:start + 3]
            cols = st.columns(3, gap="medium")

            for col, product in zip(cols, row_products):

                with col:
                    display_product_card(product, "shop")



# ==========================================
# AI ASSISTANT PAGE
# ==========================================

elif page == "AI Assistant":

    st.markdown("""
    <div class="chat-intro">
        <h3>🤖 SmartShop AI Assistant</h3>
        <p>Your shopping helper. Ask about products, recommendations,
        orders, delivery and returns.</p>
    </div>
    """, unsafe_allow_html=True)

    # RESPONSE FUNCTION
    def get_ai_response(message):

        msg = message.lower()

        if "return" in msg or "refund" in msg:
            return (
                "Our return window is 14 days from delivery. "
                "Please submit a support ticket with your order details."
            )

        elif "order" in msg or "track" in msg or "delivery" in msg:
            return (
                "For order assistance, please submit a support ticket "
                "under Order & Delivery."
            )

        elif "recommend" in msg or "suggest" in msg:
            return (
                "Here are some recommendations:\n\n"
                "🎧 Wireless Headphones - PKR 7,999\n\n"
                "⌚ Smart Watch - PKR 11,999\n\n"
                "🔊 Bluetooth Speaker - PKR 3,999\n\n"
                "🎒 Everyday Backpack - PKR 4,499"
            )

        elif "headphone" in msg:
            return "Wireless Headphones are available for PKR 7,999."

        elif "watch" in msg:
            return "Our Smart Watch is available for PKR 11,999."

        elif "backpack" in msg or "bag" in msg:
            return "Our Everyday Backpack is available for PKR 4,499."

        elif "speaker" in msg:
            return "Our Bluetooth Speaker is available for PKR 3,999."

        elif "lamp" in msg:
            return "Our Desk Lamp is available for PKR 2,700."

        elif "mug" in msg:
            return "Our Travel Mug is available for PKR 1,875."

        elif "price" in msg or "product" in msg:
            return (
                "You can explore all six products in the Shop section. "
                "Use the category filter to find products easily."
            )

        elif "hello" in msg or "hi" in msg:
            return (
                "Hello! 👋 Welcome to SmartShop AI. "
                "How can I help you with your shopping today?"
            )

        else:
            return (
                "Thanks for your question! I can help with product "
                "information, prices, recommendations, orders, "
                "delivery and returns."
            )

    # SUGGESTED QUESTIONS
    st.markdown("### 💡 Suggested Questions")
    st.caption("Click any question to get an instant answer.")

    suggestions = [
        "Recommend a product",
        "What headphones do you have?",
        "Tell me about returns",
        "How can I track my order?"
    ]

    suggestion_cols = st.columns(2)

    for i, suggestion in enumerate(suggestions):

        with suggestion_cols[i % 2]:

            if st.button(
                suggestion,
                key=f"suggestion_{i}",
                use_container_width=True
            ):

                answer = get_ai_response(suggestion)

                st.session_state.chat.append(
                    ("user", suggestion)
                )

                st.session_state.chat.append(
                    ("assistant", answer)
                )

                st.rerun()

    st.divider()

    # DISPLAY CHAT HISTORY
    st.markdown("### 💬 Conversation")

    if not st.session_state.chat:

        st.info(
            "Welcome to SmartShop AI! Select a suggested question "
            "or type your own question below."
        )

    for role, message in st.session_state.chat:

        with st.chat_message(role):
            st.write(message)

    # CUSTOM QUESTION INPUT
    prompt = st.chat_input("Ask SmartShop AI something...")

    if prompt:

        answer = get_ai_response(prompt)

        st.session_state.chat.append(
            ("user", prompt)
        )

        st.session_state.chat.append(
            ("assistant", answer)
        )

        st.rerun()

    # CLEAR CHAT
    if st.session_state.chat:

        if st.button("🗑️ Clear Conversation"):

            st.session_state.chat = []
            st.rerun()



# ==========================================
# MY CART PAGE
# ==========================================

elif page == "My Cart":

    st.markdown(
        '<div class="section-title">🛒 My Shopping Cart</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Review your selected products and order details.</div>',
        unsafe_allow_html=True
    )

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

            st.markdown("### Your Selected Items")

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
                            "Remove Item",
                            key=f"remove_{product_id}",
                            use_container_width=True
                        ):
                            del st.session_state.cart[product_id]

                            # Keep the user on My Cart
                            st.session_state.next_page = "My Cart"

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
                    "Customer Name",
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
# SUPPORT PAGE
# ==========================================

elif page == "Support":

    st.markdown(
        '<div class="section-title">💬 Customer Support</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">We are here to help you with your shopping experience.</div>',
        unsafe_allow_html=True
    )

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

    st.markdown("### Send Us a Support Request")

    with st.form("support_form"):

        name = st.text_input(
            "Your Name",
            placeholder="Enter your full name"
        )

        email = st.text_input(
            "Your Email",
            placeholder="example@email.com"
        )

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
