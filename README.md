# Saffron Courtyard – AI Restaurant Agent

A student assignment demo built with **Pydantic AI + Gemini + Streamlit**.

## Features
- Answers restaurant questions using the supplied Saffron Courtyard knowledge base.
- Saves confirmed food orders to `data/orders.csv`.
- Books tables to `data/reservations.csv`, checking capacity and overlapping 90-minute bookings.
- Records valid complaints to `data/complaints.csv`.
- Keeps the chat transcript during the Streamlit session.

## Requirements
- Python 3.11 or newer.
- A Gemini API key from Google AI Studio.
- Internet connection for Gemini.

## Setup in VS Code (Windows)
1. Extract the ZIP file.
2. Open the extracted `saffron_courtyard_restaurant_agent` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Make a copy of `.env.example` and rename the copy to `.env`.
7. Open `.env` and replace `your_gemini_api_key_here` with your own Gemini API key. Do not share or upload this file to GitHub.
8. Run the app:

   ```powershell
   streamlit run app.py
   ```

## Example prompts to test
1. "Show me the menu and prices."
2. "Do you have vegetarian food?"
3. "What are your opening hours on Friday?"
4. "Can you deliver to DHA? What is the fee?"
5. "I want to order two chicken biryanis and one garlic naan." (The agent should collect details, explain total, and ask for confirmation before saving.)
6. "Please book a table for 4 people tomorrow at 7 PM." (The agent should collect name and email, then use the booking tool.)
7. "I want to complain about order ID WRONG-123." (Should refuse to record an unknown Order ID.)
8. Try two reservations for the same suitable table at overlapping times. The second booking should not be confirmed.
9. Ask an unrelated question, such as "Write me a poem about space." The agent should politely refuse.
10. Ask about an allergen-free guarantee. The agent must explain that the kitchen handles several allergens and cannot guarantee an allergen-free dish.

## CSV files
All three CSV files are created with the exact required column headings:
- `orders.csv`
- `reservations.csv`
- `complaints.csv`

## Important assignment notes / current scope
- The assignment's knowledge base says orders may be cancelled within 5 minutes and reservations at least 2 hours ahead. This starter version records orders/reservations/complaints but does **not yet implement cancel/modify/status-check tools**.
- Email confirmation, admin dashboard, live deployment, and multilingual Urdu/Roman Urdu support are optional bonus features and are not included in this starter version.
- Complaint submission checks that the Order ID exists and that the order is within 24 hours.
- Reservation availability is checked against the CSV file. This is suitable for a local student demo; a production system should use a transactional database to prevent simultaneous booking races.
- Use made-up customer data when demonstrating the app.

## Architecture
```text
Customer
   |
Streamlit chat interface
   |
Pydantic AI agent (Gemini)
   |
   +-- Knowledge-base tool -> restaurant_data.py
   +-- Order tool -> validates and writes orders.csv
   +-- Reservation tool -> checks tables/time conflicts and writes reservations.csv
   +-- Complaint tool -> checks Order ID/time and writes complaints.csv
```
