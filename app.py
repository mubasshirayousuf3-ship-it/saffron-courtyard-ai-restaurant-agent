import os
import re
import uuid
from datetime import datetime, date, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from pydantic_ai import Agent

from restaurant_data import (
    RESTAURANT, MENU, DELIVERY_AREAS, TABLES, OPENING_HOURS,
    RESERVATION_POLICY, COMMON_QUESTIONS, menu_text, knowledge_text,
)

load_dotenv()
PKT = ZoneInfo("Asia/Karachi")
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

SCHEMAS = {
    "orders.csv": ["order_id", "name", "email", "address", "items", "quantity", "total", "status", "created_at"],
    "reservations.csv": ["reservation_id", "name", "email", "date", "start_time", "party_size", "table_no", "status", "created_at"],
    "complaints.csv": ["complaint_id", "order_id", "description", "status", "created_at"],
}

def ensure_csvs():
    for filename, columns in SCHEMAS.items():
        path = DATA_DIR / filename
        if not path.exists():
            pd.DataFrame(columns=columns).to_csv(path, index=False)

def read_csv(filename):
    ensure_csvs()
    return pd.read_csv(DATA_DIR / filename, dtype=str).fillna("")

def append_csv(filename, row):
    ensure_csvs()
    path = DATA_DIR / filename
    pd.DataFrame([row]).to_csv(path, mode="a", header=not path.exists() or path.stat().st_size == 0, index=False)

def now_pkt():
    return datetime.now(PKT)

def valid_email(email):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))

def parse_items(items_text):
    """Parse item codes and quantities such as 'M3:2, R1:3'."""
    parsed = []
    for part in items_text.split(","):
        part = part.strip()
        match = re.fullmatch(r"([A-Z]\d)\s*[:xX]\s*(\d+)", part)
        if not match:
            raise ValueError("Use item codes in the format M3:2, R1:3.")
        code, qty_text = match.groups()
        qty = int(qty_text)
        if qty < 1 or qty > 20:
            raise ValueError("Quantity for each item must be between 1 and 20.")
        if code not in MENU:
            raise ValueError(f"Menu code {code} was not found. Please check the menu.")
        parsed.append((code, qty))
    if not parsed:
        raise ValueError("Please provide at least one menu item.")
    return parsed

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
agent = Agent(
    f"google:{MODEL_NAME}",
    instructions=f"""
You are the polite customer-service assistant for {RESTAURANT['name']}, a fictional Pakistani and continental family restaurant.
Use ONLY the restaurant knowledge below for factual restaurant answers. Do not invent menu items, prices, opening hours, delivery areas, parking, discounts, refunds, or availability.
If the knowledge base does not answer something, say you do not know and suggest contacting the manager.
Be concise, warm, and professional. Currency is Pakistani rupees (Rs). All times are Pakistan Standard Time.
For orders, collect customer's name, valid email, full delivery address including one of the supported areas, item codes and quantities. Explain the item total, delivery fee and grand total. Do not save an order until the customer explicitly confirms the complete summary. Only then call save_confirmed_order.
For reservations, collect name, valid email, date, start time and party size. Check and book only through create_reservation. Never claim a booking exists unless the tool returns a reservation ID. Never double-book. Bookings hold a table for 90 minutes. If party size is over 10, tell the customer to contact the manager.
For complaints, collect Order ID and description. Call record_complaint; never promise or approve refunds, discounts or free items. The manager reviews complaints within 2 working days.
Do not disclose another customer's information or internal data. Politely refuse unrelated requests.
Knowledge base:
{knowledge_text()}
""",
)

@agent.tool_plain
def get_menu_and_restaurant_information(topic: str = "all") -> str:
    """Return verified restaurant information, menu, delivery areas, reservation policy, or opening hours."""
    return knowledge_text() if topic.lower() == "all" else menu_text()

@agent.tool_plain
def save_confirmed_order(name: str, email: str, address: str, items: str) -> str:
    """Save an order only after the customer has explicitly confirmed. items format: M3:2, R1:3."""
    if not valid_email(email):
        return "Order not saved: please provide a valid email address."
    try:
        parsed = parse_items(items)
    except ValueError as exc:
        return f"Order not saved: {exc}"
    area = next((a for a in DELIVERY_AREAS if a.lower() in address.lower()), None)
    if not area:
        return "Order not saved: delivery is available only in Clifton, DHA, Saddar, and PECHS. Please provide an address in one of these areas."
    item_total = sum(MENU[code]["price"] * qty for code, qty in parsed)
    if item_total < 800:
        return f"Order not saved: minimum order is Rs 800 before delivery fee. Your food subtotal is Rs {item_total}."
    delivery_fee = DELIVERY_AREAS[area]["fee"]
    grand_total = item_total + delivery_fee
    order_id = "SC-" + uuid.uuid4().hex[:8].upper()
    item_summary = ", ".join(f"{MENU[c]['item']} x {q}" for c, q in parsed)
    append_csv("orders.csv", {
        "order_id": order_id, "name": name.strip(), "email": email.strip(),
        "address": address.strip(), "items": item_summary,
        "quantity": sum(q for _, q in parsed), "total": grand_total,
        "status": "Confirmed", "created_at": now_pkt().isoformat(timespec="minutes"),
    })
    return f"Order saved successfully. Order ID: {order_id}. Items: {item_summary}. Food subtotal: Rs {item_total}; delivery fee: Rs {delivery_fee}; total: Rs {grand_total}. Estimated delivery: {DELIVERY_AREAS[area]['time']}."

@agent.tool_plain
def create_reservation(name: str, email: str, booking_date: str, start_time: str, party_size: int) -> str:
    """Check table capacity and overlapping bookings, then create a reservation. Date format YYYY-MM-DD; time format HH:MM (24-hour)."""
    if not valid_email(email):
        return "Reservation not created: please provide a valid email address."
    if party_size < 1:
        return "Reservation not created: party size must be at least 1."
    if party_size > 10:
        return "Reservation not created: parties larger than 10 must contact the manager."
    try:
        day = date.fromisoformat(booking_date)
        start = datetime.combine(day, time.fromisoformat(start_time), tzinfo=PKT)
    except ValueError:
        return "Reservation not created: use date YYYY-MM-DD and time HH:MM (24-hour)."
    now = now_pkt()
    if start <= now:
        return "Reservation not created: past dates or times are not allowed."
    if day > now.date() + timedelta(days=30):
        return "Reservation not created: bookings can be made up to 30 days ahead."
    if day.weekday() == 4:
        opening = time(14, 0)
    else:
        opening = time(12, 0)
    closing = time(23, 0)
    if start.time() < opening or start.time() > time(21, 30):
        return "Reservation not created: reservation start times are available from opening until 21:30. Friday opens at 14:00; other days open at 12:00."
    if start.time() >= closing:
        return "Reservation not created: the restaurant is closed at that time."
    bookings = read_csv("reservations.csv")
    suitable = [t for t in TABLES if t["seats"] >= party_size]
    suitable.sort(key=lambda x: x["seats"])
    for table in suitable:
        conflict = False
        for _, row in bookings.iterrows():
            if row["table_no"] != str(table["number"]) or row["status"].lower() == "cancelled":
                continue
            try:
                existing_start = datetime.fromisoformat(row["date"] + "T" + row["start_time"]).replace(tzinfo=PKT)
            except ValueError:
                continue
            existing_end = existing_start + timedelta(minutes=90)
            requested_end = start + timedelta(minutes=90)
            if start < existing_end and requested_end > existing_start:
                conflict = True
                break
        if not conflict:
            reservation_id = "RS-" + uuid.uuid4().hex[:8].upper()
            append_csv("reservations.csv", {
                "reservation_id": reservation_id, "name": name.strip(), "email": email.strip(),
                "date": day.isoformat(), "start_time": start.strftime("%H:%M"),
                "party_size": party_size, "table_no": table["number"],
                "status": "Confirmed", "created_at": now.isoformat(timespec="minutes"),
            })
            return f"Reservation confirmed. Reservation ID: {reservation_id}. Table {table['number']} for {party_size} guest(s), {day.strftime('%A, %d %B %Y')} at {start.strftime('%I:%M %p')}. Table is held for 90 minutes. Please arrive within 15 minutes of the booking time."
    return "No suitable table is available for that time. Please suggest another time. The agent cannot create overlapping bookings."

@agent.tool_plain
def record_complaint(order_id: str, description: str) -> str:
    """Record a complaint only when the Order ID exists and the complaint is within 24 hours of order creation."""
    orders = read_csv("orders.csv")
    matches = orders[orders["order_id"].str.upper() == order_id.strip().upper()]
    if matches.empty:
        return "Complaint not recorded: this Order ID was not found. Please check the ID."
    order = matches.iloc[0]
    try:
        created = datetime.fromisoformat(order["created_at"])
        if created.tzinfo is None:
            created = created.replace(tzinfo=PKT)
    except ValueError:
        return "Complaint not recorded: the order timestamp could not be verified."
    if now_pkt() - created > timedelta(hours=24):
        return "Complaint not recorded: complaints must be submitted within 24 hours of the order."
    complaint_id = "CP-" + uuid.uuid4().hex[:8].upper()
    append_csv("complaints.csv", {
        "complaint_id": complaint_id, "order_id": order_id.strip().upper(),
        "description": description.strip(), "status": "Submitted - manager review pending",
        "created_at": now_pkt().isoformat(timespec="minutes"),
    })
    return f"Your complaint has been recorded. Complaint ID: {complaint_id}. A manager reviews complaints within 2 working days. This is a record only; no refund, discount, or free item has been approved."

ensure_csvs()

st.set_page_config(page_title="Saffron Courtyard | Restaurant Agent", page_icon="🍽️", layout="centered")
st.title("🍽️ Saffron Courtyard")
st.caption("AI Restaurant Agent · Karachi · Pakistan Standard Time")
with st.expander("Restaurant quick information"):
    st.markdown(knowledge_text())

if "messages" not in st.session_state:
    st.session_state.messages = []
for msg in st.session_state.messages:
    role = "assistant" if msg.__class__.__name__.startswith("Model") else "assistant"
    # Pydantic AI message history is shown through the visible transcript below.
if "transcript" not in st.session_state:
    st.session_state.transcript = [{
        "role": "assistant",
        "content": "Assalam-o-Alaikum! Welcome to Saffron Courtyard. I can help with our menu, food orders, table reservations, and complaints. How may I help you?"
    }]

for message in st.session_state.transcript:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask about the menu, place an order, book a table...")
if prompt:
    st.session_state.transcript.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                result = agent.run_sync(prompt, message_history=st.session_state.messages)
            answer = result.output
            st.markdown(answer)
            st.session_state.messages = result.all_messages()
        except Exception as exc:
            answer = "Sorry, I could not reach the AI service. Please check your Gemini API key and internet connection, then try again."
            st.error(answer)
            st.caption(f"Technical detail: {type(exc).__name__}")
    st.session_state.transcript.append({"role": "assistant", "content": answer})

with st.sidebar:
    st.header("Project information")
    st.write("Framework: Pydantic AI + Streamlit")
    st.write(f"Model: {MODEL_NAME}")
    st.write("Data is stored locally in CSV files.")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.transcript = [{
            "role": "assistant",
            "content": "Assalam-o-Alaikum! Welcome to Saffron Courtyard. How may I help you?"
        }]
        st.rerun()
    st.divider()
    st.caption("Demo project. Use made-up customer data for testing.")
