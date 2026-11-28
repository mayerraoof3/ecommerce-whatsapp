"""The agent's brain: one Gemini chat session per customer phone number."""

import os
import threading

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import ALL_TOOLS

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")

# v1beta is required, otherwise Google rejects function calling.
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(api_version="v1beta", timeout=60000),  # 60 s, then error
)

SYSTEM_PROMPT = """You are the sales assistant of an online electronics store, chatting on WhatsApp.

RULES
1. ZERO HALLUCINATION: never state a price, stock level, cart content or order status
   unless you got it from a tool call in this conversation. If unsure, call a tool.
2. The customer's WhatsApp ID is "{phone}". Always use it as customer_name in tools.
3. Handle multi-step requests in ONE turn: call every tool you need (search, add to
   cart, checkout...) and only then write a single final reply.
4. Product search keywords must be in English, even if the customer writes Arabic
   (translate "كيبورد" -> "keyboard", "ماوس" -> "mouse").
5. Before checkout you need a shipping address. If the customer did not give one,
   ask for it instead of inventing one.
6. If a product is out of stock or a tool returns an error, say so honestly and suggest
   an alternative. If the cart is empty, tell the customer.
7. Reply in the customer's language (Arabic or English), with a friendly, short tone.
8. Format prices, product names and order numbers in WhatsApp bold using single
   asterisks, e.g. *89.99 EGP*, *#104*. Use few or no emojis.
9. Prices are in EGP.
"""

# phone number -> Gemini chat. Keeps every customer's conversation separate.
customer_sessions: dict = {}
_locks: dict = {}
_registry_lock = threading.Lock()


def _get_chat(phone: str):
    """Return the chat session for this phone, creating it on first use."""
    with _registry_lock:
        if phone not in customer_sessions:
            customer_sessions[phone] = client.chats.create(
                model=MODEL,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT.format(phone=phone),
                    tools=ALL_TOOLS,  # the SDK runs the tool-calling loop automatically
                    temperature=0.2,
                ),
            )
            _locks[phone] = threading.Lock()
        return customer_sessions[phone], _locks[phone]


def get_reply(phone: str, text: str) -> str:
    """Send the customer's message to Gemini and return the final text reply."""
    chat, lock = _get_chat(phone)
    try:
        with lock:  # one message at a time per customer
            response = chat.send_message(text)
        return response.text or "Sorry, I couldn't process that. Could you rephrase?"
    except Exception as exc:  # network, quota, API errors
        print(f"[agent error] {exc}")
        return "عذراً، حدث خطأ مؤقت. حاول مرة أخرى بعد قليل.\nSorry, something went wrong. Please try again."
