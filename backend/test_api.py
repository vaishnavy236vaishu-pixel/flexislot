import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

os.environ["DB_NAME"] = "flexislot_test"  # dropped and rebuilt on every run
from db import connect
from init_db import init

conn = connect(database=False)
with conn.cursor() as cur:
    cur.execute("DROP DATABASE IF EXISTS flexislot_test")
conn.close()
init()
from app import app

c = app.test_client()
day = (date.today() + timedelta(days=1)).isoformat()
user = {"name": "Test", "email": "t@x.com", "password": "password1"}
r = c.post("/api/register", json=user)
assert r.status_code == 201
assert c.post("/api/register", json=user).status_code == 409
assert c.post("/api/login", json={**user, "password": "wrong"}).status_code == 401
auth = {"Authorization": "Bearer " + r.get_json()["token"]}
order = {"date": day, "slotId": 1, "address": "1 Main St", "pincode": "609001", "items": {"1": 2}}
assert c.post("/api/orders", json=order).status_code == 401
with ThreadPoolExecutor(20) as pool:  # 20 simultaneous orders, 10 places
    codes = list(pool.map(lambda _: app.test_client().post("/api/orders", json=order, headers=auth).status_code, range(20)))
assert sorted(codes) == [201] * 10 + [409] * 10, codes
assert c.get(f"/api/slots?date={day}").get_json()[0]["booked"] == 10
assert c.post("/api/orders", json=order, headers={"Authorization": "Bearer junk"}).status_code == 401
os.environ["ADMIN_KEY"] = "k"
assert c.get(f"/api/admin/groups?date={day}").status_code == 403
g = c.get(f"/api/admin/groups?date={day}", headers={"X-Admin-Key": "k"}).get_json()["slots"][0]
assert [len(x["orders"]) for x in g["groups"]] == [10] and not g["unlocated"]
assert 0 < g["groups"][0]["km"] < g["groups"][0]["separateKm"]
print("All API tests passed")
