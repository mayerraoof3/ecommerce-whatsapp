# WhatsApp E-Commerce AI Agent

A Gemini-powered WhatsApp agent that searches products, manages carts, checks out,
tracks and cancels orders through a FastAPI + SQLite store. It can run several tools
in a single turn (Multi-Tool Calling) and never states prices or stock without
calling the backend (Zero Hallucination).

## Architecture
WhatsApp (neonize `bot.py`) -> Gemini 2.5 (`agent.py`) -> 10 tools (`tools.py`) -> FastAPI + SQLite (`backend/`)

Each customer phone number gets its own chat session (`customer_sessions[phone]`).

## Setup (macOS / Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then put your Gemini key in .env
```
Get a key at https://aistudio.google.com/apikey.

## Run
1. Backend (terminal 1):
   ```bash
   cd backend
   python seed_data.py       # first time only
   uvicorn main:app --reload
   ```
2. Terminal simulator (terminal 2, project root):
   ```bash
   python simulate_chat.py
   ```
3. WhatsApp bot (terminal 2, project root):
   ```bash
   python bot.py
   ```
   Scan the QR code: WhatsApp -> Settings -> Linked Devices -> Link a Device.

## Example
> Is the mechanical keyboard and gaming mouse available? Add one of each to my cart and check out to Cairo - Maadi.

The agent calls `search_products` x2, `add_item_to_cart` x2, `checkout_cart`, then sends one reply.

## Tools
`list_categories`, `search_products`, `get_product_details`, `get_customer_cart`,
`add_item_to_cart`, `remove_cart_item`, `clear_customer_cart`, `checkout_cart`,
`track_order`, `cancel_order`
