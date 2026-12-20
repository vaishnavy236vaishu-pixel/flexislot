"""FlexiSlot REST API backed by MySQL (Phase 3)."""
import os
import re
from datetime import date, datetime, timedelta

import pymysql
from flask import Flask, jsonify, request
from itsdangerous import BadData, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from db import transaction
from grouping import group_orders
from routing import plan_route

app = Flask(__name__, static_folder="../frontend/dist", static_url_path="")  # serves the built React app

DAYS_AHEAD = 3
# Signed, expiring tokens: nothing is stored, so restarts and several server workers are fine
serializer = URLSafeTimedSerializer(os.getenv("SECRET_KEY", "dev-only-change-me"))


def current_user():
    try:
        return serializer.loads(request.headers.get("Authorization", "").removeprefix("Bearer "), max_age=7 * 86400)
    except BadData:
        return None


def error(message, status=400):
    return jsonify(error=message), status


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def text(data, field):
    return str(data.get(field) or "").strip()


def slot_list(cur, day):
    cur.execute("""SELECT s.id, s.label, HOUR(s.start_time) AS start,
                          COALESCE(b.capacity, s.capacity) AS capacity, COALESCE(b.booked, 0) AS booked
                   FROM delivery_slots s LEFT JOIN slot_bookings b
                     ON b.slot_id = s.id AND b.booking_date = %s ORDER BY s.id""", (day,))
    now = datetime.now()
    return [{**row, "closed": day == now.date() and now.hour >= row.pop("start")} for row in cur.fetchall()]


def parse_day(value):
    try:
        day = date.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return day if 0 <= (day - date.today()).days < DAYS_AHEAD else None


def session(user):
    token = serializer.dumps(user["id"])
    return jsonify(token=token, user={"name": user["name"], "email": user["email"]})


@app.post("/api/register")
def register():
    data = body()
    name, email, password = text(data, "name"), text(data, "email").lower(), str(data.get("password") or "")
    if not name or "@" not in email or len(password) < 8:
        return error("Enter a name, a valid email and a password of 8 or more characters.")
    try:
        with transaction() as cur:
            cur.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                        (name, email, generate_password_hash(password)))
            user = {"id": cur.lastrowid, "name": name, "email": email}
    except pymysql.err.IntegrityError:
        return error("That email is already registered. Log in instead.", 409)
    return session(user), 201


@app.post("/api/login")
def login():
    data = body()
    email = text(data, "email").lower()
    with transaction() as cur:
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
    if not user or not check_password_hash(user["password_hash"], str(data.get("password") or "")):
        return error("Email or password is incorrect.", 401)
    return session(user)


def all_products(cur):
    cur.execute("SELECT id, name, price FROM products ORDER BY id")
    return [{**p, "price": float(p["price"])} for p in cur.fetchall()]


@app.get("/api/products")
def products():
    with transaction() as cur:
        return jsonify(all_products(cur))


@app.get("/api/slots")
def slots():
    day = parse_day(request.args.get("date"))
    if not day:
        return error("Choose a date within the next 3 days.")
    with transaction() as cur:
        return jsonify(slot_list(cur, day))


@app.post("/api/orders")
def create_order():
    user_id = current_user()
    if not user_id:
        return error("Log in again to place your order.", 401)
    data = body()
    day, items = parse_day(data.get("date")), data.get("items")
    address, pincode = text(data, "address"), text(data, "pincode")
    if not day or not address or not re.fullmatch(r"[0-9]{6}", pincode):
        return error("Enter a valid date, address and 6-digit PIN code.")
    with transaction() as cur:
        prices = {str(p["id"]): p["price"] for p in all_products(cur)}
        if not isinstance(items, dict) or any(k not in prices or type(q) is not int or not 0 <= q <= 100 for k, q in items.items()):
            return error("Your cart has an invalid item.")
        items = {k: q for k, q in items.items() if q}
        if not items:
            return error("Your cart is empty.")
        slot_id = data.get("slotId")
        slot = next((x for x in slot_list(cur, day) if x["id"] == slot_id), None)
        if not slot or slot["closed"]:
            return error("That slot is no longer available. Choose another.", 409)
        # Create the day's counter if needed and lock it until commit
        cur.execute("""INSERT INTO slot_bookings (booking_date, slot_id, capacity) VALUES (%s, %s, %s)
                       ON DUPLICATE KEY UPDATE booked = booked""", (day, slot_id, slot["capacity"]))
        cur.execute("SELECT booked, capacity FROM slot_bookings WHERE booking_date = %s AND slot_id = %s FOR UPDATE",
                    (day, slot_id))
        row = cur.fetchone()
        if row["booked"] >= row["capacity"]:
            return error("That slot is no longer available. Choose another.", 409)
        cur.execute("UPDATE slot_bookings SET booked = booked + 1 WHERE booking_date = %s AND slot_id = %s", (day, slot_id))
        total = sum(prices[k] * q for k, q in items.items())
        cur.execute("SELECT latitude, longitude FROM pincode_locations WHERE pincode = %s", (pincode,))
        place = cur.fetchone() or {"latitude": None, "longitude": None}  # unknown PIN: order stays ungrouped
        cur.execute("""INSERT INTO orders (user_id, booking_date, slot_id, address, pincode, latitude, longitude, total)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (user_id, day, slot_id, address, pincode, place["latitude"], place["longitude"], total))
        order_id = cur.lastrowid
        cur.executemany("INSERT INTO order_items VALUES (%s, %s, %s, %s)",
                        [(order_id, int(k), q, prices[k]) for k, q in items.items()])
        cur.execute("INSERT INTO delivery_status (order_id) VALUES (%s)", (order_id,))
    return jsonify(orderId=f"FS{order_id:05d}", total=total), 201


def depot():
    return float(os.getenv("DEPOT_LAT", 13.05)), float(os.getenv("DEPOT_LNG", 80.24))


def planned(group):
    r = plan_route(depot(), [(o["latitude"], o["longitude"]) for o in group["orders"]])
    return {"center": group["center"], "orders": [group["orders"][i] for i in r["order"]],
            **{k: round(r[k], 2) for k in ("km", "arrivalKm", "separateKm")}}


@app.get("/api/admin/groups")
def groups():
    key = os.getenv("ADMIN_KEY")
    if not key or request.headers.get("X-Admin-Key") != key:
        return error("Dispatcher key required.", 403)
    try:
        day, radius = date.fromisoformat(request.args.get("date", "")), float(request.args.get("radius", 3))
    except ValueError:
        return error("Give a date (YYYY-MM-DD) and a numeric radius in km.")
    if not 0.1 <= radius <= 50:
        return error("Radius must be between 0.1 and 50 km.")
    with transaction() as cur:
        cur.execute("""SELECT id, slot_id, address, pincode, latitude, longitude FROM orders
                       WHERE booking_date = %s""", (day,))
        rows = [{**r, **{k: None if r[k] is None else float(r[k]) for k in ("latitude", "longitude")}}
                for r in cur.fetchall()]
        cur.execute("SELECT id, label FROM delivery_slots ORDER BY id")
        result = []
        for slot in cur.fetchall():
            found, unlocated = group_orders([r for r in rows if r["slot_id"] == slot["id"]], radius)
            result.append({"slotId": slot["id"], "label": slot["label"], "unlocated": unlocated,
                           "groups": [planned(g) for g in found]})
    return jsonify(date=day.isoformat(), radiusKm=radius, depot=depot(), slots=result)


@app.get("/")
def index():
    return app.send_static_file("index.html")


if __name__ == "__main__":
    app.run(port=5000, debug=True)
