"""WhatsApp bridge using neonize. Scan the QR code printed in the terminal on first run."""

from neonize.client import NewClient
from neonize.events import ConnectedEv, MessageEv

from agent import get_reply

client = NewClient("whatsapp_session.sqlite3")  # saves the login so the QR is scanned once


@client.event(ConnectedEv)
def on_connected(_: NewClient, __: ConnectedEv) -> None:
    print("WhatsApp connected. Waiting for messages...")


@client.event(MessageEv)
def on_message(c: NewClient, message: MessageEv) -> None:
    source = message.Info.MessageSource
    if source.IsFromMe or source.IsGroup:
        return

    text = message.Message.conversation or message.Message.extendedTextMessage.text
    if not text:
        return

    phone = source.Sender.User  # session key: one chat per customer
    print(f"[{phone}] {text}")
    reply = get_reply(phone, text)
    print(f"[agent -> {phone}] {reply}")
    c.reply_message(reply, message)


if __name__ == "__main__":
    client.connect()
