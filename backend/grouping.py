"""Groups orders of one delivery window by locality (leader clustering within a radius)."""
from math import asin, cos, radians, sin, sqrt


def haversine_km(a, b):
    """Great-circle distance between two (lat, lng) points in km."""
    dlat, dlng = radians(b[0] - a[0]), radians(b[1] - a[1])
    h = sin(dlat / 2) ** 2 + cos(radians(a[0])) * cos(radians(b[0])) * sin(dlng / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def group_orders(orders, radius_km=3.0):
    """Each order joins the nearest existing group whose first order (its leader) is within
    radius_km, otherwise it starts a new group. Returns (groups, unlocated)."""
    groups, unlocated = [], []
    for order in sorted(orders, key=lambda o: o["id"]):
        if order["latitude"] is None:
            unlocated.append(order)
            continue
        point = (order["latitude"], order["longitude"])
        best = min(groups, key=lambda g: haversine_km(g["leader"], point), default=None)
        if best and haversine_km(best["leader"], point) <= radius_km:
            best["orders"].append(order)
        else:
            groups.append({"leader": point, "orders": [order]})
    for g in groups:
        n = len(g["orders"])
        g["center"] = (sum(o["latitude"] for o in g["orders"]) / n, sum(o["longitude"] for o in g["orders"]) / n)
    return groups, unlocated
