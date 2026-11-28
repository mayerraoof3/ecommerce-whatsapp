"""Terminal chat simulator: test the agent without WhatsApp.

Usage:
    python simulate_chat.py              # acts as phone 201000000001
    python simulate_chat.py 201000000002 # acts as another customer
Type 'exit' to quit.
"""

import sys

from agent import get_reply


def main() -> None:
    phone = sys.argv[1] if len(sys.argv) > 1 else "201000000001"
    print(f"Chatting as customer {phone}. Type 'exit' to quit.\n")
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in {"exit", "quit"}:
            break
        if text:
            print(f"Agent: {get_reply(phone, text)}\n")


if __name__ == "__main__":
    main()
