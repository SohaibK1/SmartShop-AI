# SmartShop AI

A responsive demo e-commerce website built with FastAPI, HTML/CSS/JavaScript and SQLite. It includes a product catalog with search/filtering, a shopping cart and demo checkout, a rule-based shopping support assistant, and persistent support tickets/orders.

## Requirements
- Docker Desktop (with Docker Compose) on Windows, macOS or Linux.

## Run with Docker Compose
1. Extract this project folder.
2. Open PowerShell or a terminal in the project directory (the folder containing `docker-compose.yml`).
3. Build and start the application:

   ```powershell
   docker compose up --build -d
   ```

4. Open **http://localhost:8000** in your browser.
5. Verify the service using **http://localhost:8000/health**. Expected response: `{"status":"ok","service":"SmartShop AI"}`.
6. View logs with `docker compose logs -f`.
7. Stop the application with `docker compose down`. Data remains in the named Docker volume. To remove the database too, run `docker compose down -v`.

## Run locally without Docker (optional)
Python 3.11+ is required.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Then visit http://127.0.0.1:8000.

## API endpoints
- `GET /api/products?q=&category=` — search and filter products.
- `POST /api/chat` — send `{ "message": "..." }` to the demo assistant.
- `POST /api/tickets` — create a support ticket with `name`, `email`, `topic`, and `message`.
- `POST /api/orders` — create a demo order with `customer` and an `items` array of product `id` and `quantity`.
- `GET /health` — container health verification endpoint.

## Notes
This is an educational storefront. Checkout records a simulated order; it does not process payments or connect to shipping providers. The assistant uses simple rule-based responses, not a live external LLM. SQLite data is stored at `/data/smartshop.db` in the container and persisted by the `smartshop_data` Docker volume.
