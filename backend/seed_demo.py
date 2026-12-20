"""Fills the database with random demo orders: python seed_demo.py [count] [days_ahead]"""
import random
import sys
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from db import transaction

args = [a for a in sys.argv[1:] if not a.startswith("--")]
count = int(args[0]) if args else 40
day = date.today() + timedelta(days=int(args[1]) if len(args) > 1 else 1)
random.seed(1)
with transaction() as cur:
    if "--reset" in sys.argv:  # clears all orders and bookings, keeps users and products
        for table in ("delivery_status", "order_items", "orders", "slot_bookings"):
            cur.execute(f"DELETE FROM {table}")
    cur.execute("INSERT IGNORE INTO users (name, email, password_hash) VALUES ('Demo', 'demo@flexislot.test', %s)",
                (generate_password_hash("demo-password"),))
    cur.execute("SELECT id FROM users WHERE email = 'demo@flexislot.test'")
    user_id = cur.fetchone()["id"]
    cur.execute("SELECT * FROM pincode_locations WHERE pincode <> '609001'")
    places = cur.fetchall()
    made = 0
    for _ in range(count):
        slot, place = random.randint(1, 4), random.choice(places)
        cur.execute("INSERT INTO slot_bookings (booking_date, slot_id, capacity) VALUES (%s, %s, 10) "
                    "ON DUPLICATE KEY UPDATE booked = booked", (day, slot))
        cur.execute("UPDATE slot_bookings SET booked = booked + 1 WHERE booking_date = %s AND slot_id = %s "
                    "AND booked < capacity", (day, slot))
        if not cur.rowcount:
            continue  # slot full: skip, as the real API would refuse
        cur.execute("INSERT INTO orders (user_id, booking_date, slot_id, address, pincode, latitude, longitude, total) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, 620)",
                    (user_id, day, slot, f"{random.randint(1, 99)} {place['area']} Main Road", place["pincode"],
                     float(place["latitude"]) + random.uniform(-.012, .012), float(place["longitude"]) + random.uniform(-.012, .012)))
        cur.execute("INSERT INTO delivery_status (order_id) VALUES (%s)", (cur.lastrowid,))
        made += 1
print(f"Created {made} demo orders for {day}")
