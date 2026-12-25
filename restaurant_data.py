RESTAURANT = {
    "name": "Saffron Courtyard",
    "type": "Pakistani and continental family restaurant",
    "address": "Block 4, Clifton, Karachi (fictional address)",
    "services": "Dine-in, table reservations, and home delivery",
    "meat": "All meat is halal",
    "alcohol": "No alcohol is served",
    "payment": "Cash or card at the restaurant; cash on delivery for home orders",
}

OPENING_HOURS = {
    "Saturday to Thursday": {"open": "12:00", "close": "23:00", "last_delivery": "22:15", "last_reservation": "21:30"},
    "Friday": {"open": "14:00", "close": "23:00", "last_delivery": "22:15", "last_reservation": "21:30"},
}

MENU = {
    "S1": {"item": "Chicken corn soup", "price": 450, "allergens": "Egg"},
    "S2": {"item": "Vegetable spring rolls (6)", "price": 550, "allergens": "Gluten, soy"},
    "S3": {"item": "Dahi baray", "price": 400, "allergens": "Dairy"},
    "S4": {"item": "Fish fingers (8)", "price": 950, "allergens": "Fish, gluten, egg"},
    "M1": {"item": "Chicken karahi (half)", "price": 1400, "allergens": "Dairy"},
    "M2": {"item": "Mutton karahi (half)", "price": 2600, "allergens": "Dairy"},
    "M3": {"item": "Chicken biryani (single)", "price": 550, "allergens": "Dairy"},
    "M4": {"item": "Daal makhani (vegetarian)", "price": 700, "allergens": "Dairy"},
    "M5": {"item": "Grilled chicken with vegetables", "price": 1250, "allergens": "Dairy"},
    "M6": {"item": "Beef burger with fries", "price": 900, "allergens": "Gluten, dairy, egg"},
    "M7": {"item": "Vegetable Alfredo pasta", "price": 1100, "allergens": "Gluten, dairy"},
    "B1": {"item": "Chicken tikka (quarter)", "price": 500, "allergens": "Dairy"},
    "B2": {"item": "Seekh kebab, beef (4)", "price": 900, "allergens": "None listed"},
    "B3": {"item": "Malai boti (8 pieces)", "price": 950, "allergens": "Dairy"},
    "R1": {"item": "Tandoori roti", "price": 40, "allergens": "Gluten"},
    "R2": {"item": "Garlic naan", "price": 180, "allergens": "Gluten, dairy"},
    "D1": {"item": "Gulab jamun (4)", "price": 350, "allergens": "Dairy, gluten"},
    "D2": {"item": "Kheer", "price": 300, "allergens": "Dairy, nuts"},
    "D3": {"item": "Chocolate brownie", "price": 500, "allergens": "Gluten, dairy, egg"},
    "K1": {"item": "Mint margarita", "price": 350, "allergens": "None listed"},
    "K2": {"item": "Sweet or salted lassi", "price": 300, "allergens": "Dairy"},
    "K3": {"item": "Soft drink (345 ml)", "price": 150, "allergens": "None listed"},
    "K4": {"item": "Mineral water (500 ml)", "price": 80, "allergens": "None listed"},
}

DELIVERY_AREAS = {
    "Clifton": {"fee": 100, "time": "30 to 40 minutes"},
    "DHA": {"fee": 150, "time": "35 to 50 minutes"},
    "Saddar": {"fee": 200, "time": "40 to 55 minutes"},
    "PECHS": {"fee": 250, "time": "45 to 60 minutes"},
}

TABLES = [
    {"number": 1, "seats": 2, "location": "Indoor"},
    {"number": 2, "seats": 2, "location": "Indoor"},
    {"number": 3, "seats": 2, "location": "Indoor"},
    {"number": 4, "seats": 4, "location": "Indoor"},
    {"number": 5, "seats": 4, "location": "Indoor"},
    {"number": 6, "seats": 4, "location": "Indoor"},
    {"number": 7, "seats": 4, "location": "Indoor"},
    {"number": 8, "seats": 6, "location": "Family hall"},
    {"number": 9, "seats": 6, "location": "Family hall"},
    {"number": 10, "seats": 10, "location": "Private room"},
]

RESERVATION_POLICY = [
    "Each booking holds one table for 90 minutes; bookings on the same table must not overlap.",
    "First time is the opening time. Book up to 30 days ahead.",
    "Assign the smallest free table that fits the party. Parties above 10 must contact the manager.",
    "Tables are held for 15 minutes after the start time.",
    "Cancel at least 2 hours ahead. No booking fee.",
]

COMMON_QUESTIONS = {
    "Vegetarian food": "S2, S3, M4 and M7, plus breads, desserts D1 to D3 and drinks. D3 contains egg.",
    "Allergies": "The kitchen handles nuts, gluten, dairy, egg, fish and soy, so no dish can be guaranteed allergen-free.",
    "Parking": "Free parking for dine-in guests.",
    "Unknown questions": "If information is not covered here, the agent should say it does not know and suggest asking the manager.",
}

def menu_text():
    lines = []
    for code, item in MENU.items():
        lines.append(f"{code} | {item['item']} | Rs {item['price']} | Allergens: {item['allergens']}")
    return "\n".join(lines)

def knowledge_text():
    hours = "\n".join(f"{d}: {v['open']} to {v['close']}; last delivery order {v['last_delivery']}; last reservation start {v['last_reservation']}" for d, v in OPENING_HOURS.items())
    delivery = "\n".join(f"{a}: fee Rs {v['fee']}, estimated {v['time']}" for a, v in DELIVERY_AREAS.items())
    tables = "\n".join(f"Table {t['number']}: {t['seats']} seats, {t['location']}" for t in TABLES)
    policies = "\n".join(f"- {p}" for p in RESERVATION_POLICY)
    faq = "\n".join(f"{k}: {v}" for k, v in COMMON_QUESTIONS.items())
    return f"""ABOUT
{RESTAURANT['name']} is a fictional {RESTAURANT['type']} at {RESTAURANT['address']}.
Services: {RESTAURANT['services']}. {RESTAURANT['meat']}. {RESTAURANT['alcohol']}.
Payment: {RESTAURANT['payment']}.

OPENING HOURS
{hours}

MENU (all prices in Rs, tax included)
{menu_text()}

DELIVERY
{delivery}
No delivery to other areas. Minimum food order Rs 800 before delivery fee. Maximum quantity is 20 of any one item; larger orders must be arranged with the manager.

TABLES
{tables}

RESERVATION POLICY
{policies}

ORDERS, CANCELLATIONS AND COMPLAINTS
- An order is placed only after the customer confirms the items, total and address.
- Orders can be cancelled within 5 minutes of confirmation.
- Complaints need a valid Order ID and should be made within 24 hours. A manager reviews them within 2 working days.
- The agent records complaints but cannot promise or approve refunds, discounts or free items.

COMMON QUESTIONS
{faq}
"""
