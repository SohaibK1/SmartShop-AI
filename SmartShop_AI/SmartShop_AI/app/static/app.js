
let cart = [];
let allProducts = [];

// ==========================================
// FORMAT PRICE
// ==========================================

function formatPrice(amount) {
    return '$' + Number(amount).toFixed(2);
}

// ==========================================
// DISPLAY PRODUCTS WITH IMAGES
// ==========================================

async function renderProducts() {

    const q = document.getElementById('search').value;
    const category = document.getElementById('category').value;

    try {

        const res = await fetch(
            `/api/products?q=${encodeURIComponent(q)}&category=${encodeURIComponent(category)}`
        );

        if (!res.ok) {
            throw new Error('Unable to load products');
        }

        allProducts = await res.json();

        document.getElementById('result-count').textContent =
            `${allProducts.length} products`;

        document.getElementById('products').innerHTML =
            allProducts.map(p => `

                <article class="product-card">

                    <div class="product-art">

                        ${p.image
                            ? `<img src="${p.image}" alt="${p.name}" loading="lazy"
                               onerror="this.style.display='none';this.nextElementSibling.style.display='block';">`
                            : ''
                        }

                        <span class="product-fallback"
                            style="display:${p.image ? 'none' : 'block'}">
                            ${p.emoji}
                        </span>

                    </div>

                    <div class="product-info">

                        <span class="category">
                            ${p.category}
                        </span>

                        <h3>${p.name}</h3>

                        <p>${p.description}</p>

                        <div class="product-bottom">

                            <strong>
                                ${formatPrice(p.price)}
                            </strong>

                            <button onclick="addToCart(${p.id})">
                                Add to cart +
                            </button>

                        </div>

                    </div>

                </article>

            `).join('') ||

            '<p>No products found. Try another search.</p>';

    } catch (error) {

        console.error(error);

        document.getElementById('products').innerHTML =
            '<p>Unable to load products. Please try again.</p>';
    }
}


// ==========================================
// ADD PRODUCT TO CART
// ==========================================

function addToCart(id) {

    const product = allProducts.find(p => p.id === id);

    if (!product) return;

    const item = cart.find(p => p.id === id);

    if (item) {

        item.quantity++;

    } else {

        cart.push({
            ...product,
            quantity: 1
        });

    }

    updateCart();
}


// ==========================================
// UPDATE SHOPPING CART
// ==========================================

function updateCart() {

    const count = cart.reduce(
        (total, item) => total + item.quantity,
        0
    );

    document.getElementById('cart-count').textContent = count;

    document.getElementById('cart-items').innerHTML =

        cart.length

        ? cart.map(item => `

            <div class="cart-line">

                <span>
                    ${item.emoji} ${item.name}

                    <small>
                        ${formatPrice(item.price)} × ${item.quantity}
                    </small>

                </span>

                <span>

                    ${formatPrice(item.price * item.quantity)}

                    <button onclick="removeItem(${item.id})">
                        ✕
                    </button>

                </span>

            </div>

        `).join('')

        : '<p>Your cart is empty.</p>';

    const total = cart.reduce(
        (sum, item) => sum + item.price * item.quantity,
        0
    );

    document.getElementById('cart-total').textContent =
        formatPrice(total);
}


// ==========================================
// REMOVE PRODUCT FROM CART
// ==========================================

function removeItem(id) {

    cart = cart.filter(item => item.id !== id);

    updateCart();
}


// ==========================================
// OPEN AND CLOSE CART
// ==========================================

function toggleCart() {

    document.getElementById('cart-overlay')
        .classList.toggle('open');
}


// ==========================================
// CHECKOUT / PLACE ORDER
// ==========================================

async function checkout() {

    const result = document.getElementById('order-result');

    if (!cart.length) {

        result.textContent =
            'Add a product before placing an order.';

        return;
    }

    try {

        const response = await fetch('/api/orders', {

            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({

                customer:
                    document.getElementById('customer-name').value || 'Guest',

                items: cart.map(item => ({

                    id: item.id,

                    quantity: item.quantity

                }))

            })

        });

        const data = await response.json();

        result.textContent = response.ok

            ? `${data.message} Order #${data.order_id} · Total ${formatPrice(data.total)}`

            : data.error;

        if (response.ok) {

            cart = [];

            updateCart();

        }

    } catch (error) {

        console.error(error);

        result.textContent =
            'Unable to place order. Please try again.';
    }
}


// ==========================================
// AI SHOPPING ASSISTANT
// ==========================================

async function sendChat(e) {

    e.preventDefault();

    const input = document.getElementById('chat-input');

    const message = input.value.trim();

    if (!message) return;

    appendBubble(message, 'user');

    input.value = '';

    try {

        const response = await fetch('/api/chat', {

            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error('Chat request failed');
        }

        appendBubble(data.reply, 'bot');

    } catch (error) {

        console.error(error);

        appendBubble(
            'Sorry, something went wrong. Please try again.',
            'bot'
        );
    }
}


// ==========================================
// DISPLAY CHAT MESSAGES
// ==========================================

function appendBubble(text, type) {

    const box = document.getElementById('chat-messages');

    const bubble = document.createElement('div');

    bubble.className = 'bubble ' + type;

    bubble.textContent = text;

    box.appendChild(bubble);

    box.scrollTop = box.scrollHeight;
}


// ==========================================
// QUICK CHAT PROMPTS
// ==========================================

function quickAsk(message) {

    document.getElementById('chat-input').value = message;

    document.querySelector('.chat-form').requestSubmit();
}


// ==========================================
// SUPPORT TICKET SUBMISSION
// ==========================================

async function submitTicket(e) {

    e.preventDefault();

    const form = e.target;

    const result = document.getElementById('ticket-result');

    const payload = Object.fromEntries(
        new FormData(form)
    );

    try {

        const response = await fetch('/api/tickets', {

            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify(payload)

        });

        const data = await response.json();

        result.textContent = response.ok

            ? `${data.message} Ticket ID: #${data.ticket_id}`

            : data.error;

        if (response.ok) {

            form.reset();

        }

    } catch (error) {

        console.error(error);

        result.textContent =
            'Unable to submit ticket. Please try again.';
    }
}


// ==========================================
// INITIALIZE APPLICATION
// ==========================================

renderProducts();

updateCart();
