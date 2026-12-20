from grouping import group_orders, haversine_km

o = lambda i, lat, lng: {"id": i, "latitude": lat, "longitude": lng}
assert abs(haversine_km((13.0418, 80.2341), (13.0067, 80.2575)) - 4.8) < 0.3
groups, none = group_orders([o(1, 13.04, 80.23), o(2, 13.05, 80.24), o(3, 12.92, 80.19), o(4, None, None)], 3)
assert sorted(len(g["orders"]) for g in groups) == [1, 2] and len(none) == 1
print("Grouping tests passed")
